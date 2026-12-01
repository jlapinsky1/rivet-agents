"""
Rivet Agents — FastAPI service

POST /agent
  Body: { task, businessId, ...taskInput }

POST /chat
  Body: { messages, businessId, conversationId? }
  Returns: text/event-stream (SSE)

Adding a new agent:
  1. Create agents/<name>.py and call register_agent()
  2. Add a task case in /agent, or use /chat for conversational agents
"""

import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

load_dotenv()

# Bootstrap agent registrations
import agents.job_advisor  # noqa: F401
import agents.material_pricer  # noqa: F401
import agents.contractor_advisor  # noqa: F401

from runtime.registry import get_agent
from runtime.loop import run_agent, run_agent_stream, parse_json_output
from db.supabase_client import (
    get_work_item,
    get_work_item_for_pricing,
    save_scope_analysis,
    save_contractor_notes,
    save_materials_bom,
    get_conversation,
    upsert_conversation,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(title='Rivet Agents', lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_methods=['POST', 'GET'],
    allow_headers=['Content-Type'],
)


def err(msg: str, status: int = 400) -> JSONResponse:
    return JSONResponse({'error': msg}, status_code=status)


@app.get('/health')
def health():
    return {'status': 'ok'}


@app.post('/agent')
async def agent_router(request: Request):
    try:
        body = await request.json()
    except Exception:
        return err('Invalid JSON body')

    task = body.get('task')
    business_id = body.get('businessId')

    if not task:
        return err('task is required')
    if not business_id:
        return err('businessId is required')

    # ── refresh-scope ─────────────────────────────────────────────────────────
    # Saves contractor notes (if provided), runs job-advisor, persists scope_analysis.
    if task == 'refresh-scope':
        work_item_id = body.get('workItemId')
        contractor_notes = body.get('contractorNotes')

        if not work_item_id:
            return err('workItemId is required')

        # Persist notes first if provided
        if isinstance(contractor_notes, str):
            save_contractor_notes(work_item_id, business_id, contractor_notes)

        # Fetch work item
        item = get_work_item(work_item_id, business_id)
        if not item:
            return err('Work item not found', 404)

        # Build agent message
        lines = [f"Job: {item['title']}"]
        lines.append(
            "Interpretation rule: contractor follow-up notes are the most recent correction to scope. "
            "If they narrow or update prior customer wording, prioritize those notes unless they explicitly add new uncertainty."
        )
        if item.get('description'):
            lines.append(f"Customer description: {item['description']}")
        notes = item.get('customer_notes')
        if notes and notes != item.get('description'):
            lines.append(f"Additional notes: {notes}")
        photos = item.get('photos') or []
        lines.append(f"Photos submitted: {len(photos)}")
        cn = contractor_notes if isinstance(contractor_notes, str) else item.get('contractor_notes')
        if cn:
            lines.append(f"Contractor follow-up notes: {cn}")

        agent = get_agent('job-advisor')
        if not agent:
            return err('Agent not found', 500)

        try:
            result = run_agent(agent, '\n'.join(lines))
        except Exception as e:
            logger.exception('run_agent failed')
            return err(f'Agent error: {e}', 500)

        if result.error and not result.output:
            return err(f'Agent error: {result.error}', 500)

        parsed = parse_json_output(result.output)
        if not parsed:
            parsed = {'readyToQuote': False, 'questions': [], 'context': result.output}
        if not isinstance(parsed.get('questions'), list):
            parsed['questions'] = []

        # Persist and return
        save_scope_analysis(work_item_id, business_id, parsed)
        return JSONResponse({
            'scopeAnalysis': parsed,
            'contractorNotes': cn or '',
        })

    # ── price-materials ───────────────────────────────────────────────────────
    # Builds a Bill of Materials with Exa-sourced price ranges and persists it.
    if task == 'price-materials':
        work_item_id = body.get('workItemId')
        if not work_item_id:
            return err('workItemId is required')

        item = get_work_item_for_pricing(work_item_id, business_id)
        if not item:
            return err('Work item not found', 404)

        # Return cached BOM if already priced
        if item.get('materials_bom'):
            return JSONResponse({'bom': item['materials_bom']})

        lines = [f"Job: {item['title']}"]
        if item.get('description'):
            lines.append(f"Customer description: {item['description']}")
        if item.get('customer_notes') and item['customer_notes'] != item.get('description'):
            lines.append(f"Customer notes: {item['customer_notes']}")
        if item.get('contractor_notes'):
            lines.append(f"Contractor notes: {item['contractor_notes']}")

        # Regional context from address
        address = item.get('address')
        if address:
            lines.append(f"Customer location: {address}")

        agent = get_agent('material-pricer')
        if not agent:
            return err('Agent not found', 500)

        try:
            result = run_agent(agent, '\n'.join(lines))
        except Exception as e:
            logger.exception('material-pricer run_agent failed')
            return err(f'Agent error: {e}', 500)

        if result.error and not result.output:
            return err(f'Agent error: {result.error}', 500)

        bom = parse_json_output(result.output)
        if not bom:
            return err('Agent did not return valid BOM JSON', 500)

        save_materials_bom(work_item_id, business_id, bom)
        return JSONResponse({'bom': bom})

    return err(f'Unknown task: {task}')


@app.get('/conversation/{conversation_id}')
async def get_conversation_endpoint(conversation_id: str, businessId: str = ''):
    """Load a saved conversation for display on page load."""
    if not businessId:
        return err('businessId is required')
    conv = get_conversation(conversation_id, businessId)
    if not conv:
        return err('Not found', 404)
    return JSONResponse({'messages': conv.get('messages', [])})


@app.post('/chat')
async def chat(request: Request):
    """
    Conversational endpoint for the contractor advisor.

    Body: { messages: [{role, content}], businessId, conversationId? }
    Returns: text/event-stream SSE

    SSE event types:
      text   — streamed text token
      tool   — tool call in progress (UI shows thinking label)
      chips  — JSON array of follow-up chip suggestions
      id     — conversation id (emitted after stream, for persistence)
      done   — stream complete
    """
    try:
        body = await request.json()
    except Exception:
        return err('Invalid JSON body')

    business_id = body.get('businessId')
    incoming_messages = body.get('messages', [])
    conversation_id = body.get('conversationId')

    if not business_id:
        return err('businessId is required')
    if not incoming_messages:
        return err('messages is required')

    # Load saved conversation history if resuming
    history: list[dict] = []
    if conversation_id:
        saved = get_conversation(conversation_id, business_id)
        if saved:
            history = saved.get('messages', [])

    # Merge: history + incoming (deduplicate by using incoming as the source of truth)
    # The client sends the full conversation including history, so just use incoming.
    messages = incoming_messages

    agent = get_agent('contractor-advisor')
    if not agent:
        return err('contractor-advisor agent not found', 500)

    # Collect the full assistant reply text to persist
    assistant_reply_parts: list[str] = []

    def stream_with_persistence():
        import re as _re
        import json as _json

        chips_found: list[str] = []

        for chunk in run_agent_stream(agent, messages, business_id=business_id):
            # Intercept chips and done events to handle persistence
            if chunk.startswith('event: chips\n'):
                # Parse chips from the SSE line
                data_line = chunk.split('\ndata: ', 1)[-1].strip()
                try:
                    chips_found.extend(_json.loads(data_line))
                except Exception:
                    pass
                yield chunk

            elif chunk.startswith('event: text\n'):
                # Accumulate text for persistence (strip chips block later)
                data_line = chunk.split('\ndata: ', 1)[-1].strip()
                assistant_reply_parts.append(data_line)
                yield chunk

            elif chunk.startswith('event: done\n'):
                # Persist conversation then emit id + done
                full_reply = ''.join(assistant_reply_parts)
                # Strip <chips>...</chips> from stored text
                clean_reply = _re.sub(r'<chips>.*?</chips>', '', full_reply, flags=_re.DOTALL).strip()

                # Build updated message list to persist
                # Strip any <chips> blocks from the last user message too (shouldn't be any)
                messages_to_save = list(messages) + [
                    {'role': 'assistant', 'content': clean_reply}
                ]

                try:
                    conv_id = upsert_conversation(conversation_id, business_id, messages_to_save)
                    yield f'event: id\ndata: {conv_id}\n\n'
                except Exception as e:
                    logger.warning(f'Failed to persist conversation: {e}')

                yield chunk

            else:
                yield chunk

    return StreamingResponse(
        stream_with_persistence(),
        media_type='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'X-Accel-Buffering': 'no',
        },
    )
