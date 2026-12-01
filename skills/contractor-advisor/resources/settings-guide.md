# Settings Guide

Reference for every configurable setting. Use this to explain settings to contractors and to decide what to update.

---

## Profitability Planner

### weeklyGoal
**What it is:** The dollar amount of contribution profit the contractor wants to earn each week.

**How Rivet uses it:** This number drives the "Still needed this week" metric on the Home screen and the weekly capacity pace floor in the decision engine. When the contractor is behind on their goal, Rivet raises the minimum send price on jobs to close the gap faster.

**How to explain it:** "Your weekly goal is what you're trying to earn this week. When you're behind, Rivet starts quoting a bit higher to make up the difference. If you feel like prices have been too high lately, your goal might be set higher than your actual target."

**Typical range:** $1,500 to $5,000 per week depending on crew size.

**Key:** `weeklyGoal` (number, dollars)

---

### weeklyHours
**What it is:** How many hours the contractor normally works per week.

**How Rivet uses it:** Sets the total capacity. Jobs are measured in capacity hours (labor + travel + procurement). When committed hours approach this number, Rivet gets more selective — it will Pass on low-margin jobs and raise prices to protect remaining time.

**How to explain it:** "This is your total available time each week. Rivet uses it to know when you're running out of room. If you keep seeing Pass on jobs late in the week, check whether your hours are set right."

**Key:** `weeklyHours` (number, hours)

---

## Pricing & Costs

### minimumHourlyRate
**What it is:** The minimum contribution profit Rivet requires per hands-on labor hour.

**How Rivet uses it:** One of the pricing floors. If a job's profit-per-labor-hour falls below this, it triggers a Pass or a higher send price to meet the floor.

**How to explain it:** "This is the least you want to earn per hour of actual work. It's not your charge-out rate — it's the floor for what lands in your pocket per hour. Set it too low and you'll take jobs that eat your time without paying enough."

**Key:** `minimumHourlyRate` (number, dollars per hour)

---

### minimumPrice
**What it is:** The smallest job the contractor will take, regardless of anything else.

**How Rivet uses it:** A hard floor. No job will be quoted below this number.

**How to explain it:** "Some jobs aren't worth leaving the house for. This setting is the minimum ticket size. Any job that would quote below this automatically gets bumped up or passed."

**Key:** `minimumPrice` (number, dollars)

---

### helperRate
**What it is:** What the contractor pays per hour when they bring in help.

**How Rivet uses it:** Included in the direct cost calculation when a job requires a helper. Affects the margin and profit floors.

**How to explain it:** "If you use a helper on a job, Rivet adds their cost to figure out what the job actually cost you. Set this to what you actually pay them — not what you charge the customer."

**Key:** `helperRate` (number, dollars per hour)

---

### mileageRate
**What it is:** Cost per mile driven to and from jobs.

**How Rivet uses it:** Travel cost is computed as roundtrip miles × this rate and added to the job's direct costs.

**How to explain it:** "Driving costs money. This rate covers fuel, wear, and vehicle cost per mile. The IRS standard rate is a reasonable starting point but you can set it to whatever reflects your actual costs."

**Key:** `mileageRate` (number, dollars per mile — e.g. 0.70 for 70 cents)

---

### materialMarkup
**What it is:** The percentage added to material costs before they hit the customer's price.

**How Rivet uses it:** Applied to all material estimates. Covers your time to source materials, supplier markup, and waste.

**How to explain it:** "When Rivet estimates materials, it marks them up by this percentage before adding them to the customer's price. 20% is common. If you're often eating material costs, raise it."

**Key:** `materialMarkup` (number, percent — e.g. 20 for 20%)

---

## Advanced Engine

### minimumMargin
**What it is:** The minimum gross margin percentage Rivet requires on a job.

**How Rivet uses it:** One of the pricing floors. If the margin on a job would fall below this, Rivet raises the price or passes.

**How to explain it:** "Margin is the percentage of revenue that isn't covering direct costs. If your margin is too thin, one surprise on a job wipes out your profit. This setting is the floor below which Rivet won't go."

**Typical range:** 40% to 65% depending on the trade and market.

**Key:** `minimumMargin` (number, percent — e.g. 55 for 55%)

---

### minimumJobProfit
**What it is:** The minimum absolute dollar profit required per job, regardless of margin.

**How Rivet uses it:** Works alongside margin as a floor. A very cheap job might clear the margin percentage but still not be worth the hassle. This catches that case.

**How to explain it:** "Even if the margin looks fine on paper, some jobs just don't generate enough cash to be worth it. This sets the minimum dollar profit per job. If a job won't put at least this much in your pocket, Rivet flags it."

**Key:** `minimumJobProfit` (number, dollars)

---

### dailyCapacityLimit
**What it is:** Maximum number of jobs the contractor wants to run in a single day.

**How Rivet uses it:** Prevents the schedule from getting overloaded. Once the limit is reached, additional jobs for that day get flagged.

**How to explain it:** "Even if the hours add up, there's a practical limit to how many jobs you can coordinate in a day. This sets that ceiling."

**Key:** `dailyCapacityLimit` (number, jobs per day)

---

## Business Profile

### businessName
Business display name used in emails and the client portal.
**Key:** `businessName` (string)

### phone
Business phone number shown on quote emails and customer-facing pages.
**Key:** `phone` (string)

### email
Business contact email for customer replies.
**Key:** `email` (string)

### homeBaseAddress
Starting location used to calculate travel distance and cost to job sites.
**Key:** `homeBaseAddress` (string — full address)

---

## Service Area

Service area is managed separately from business settings. Use `get_service_area` and `update_service_area` for these.

### mode
**What it is:** How the service area is defined — either a mile radius around a center ZIP or a manually curated list of ZIP codes.

**How Rivet uses it:** When a customer submits a quote request, their ZIP is checked against this config. If they are outside the service area, the form shows an out-of-area message and blocks submission.

**How to explain it:** "Radius mode is the easiest — set your base ZIP and how far out you'll travel and Rivet handles the rest. ZIP list mode is for contractors who only cover specific corridors or municipalities."

**Values:** `'radius'` or `'zip-list'`
**Key:** `mode`

---

### centerZip
**What it is:** The ZIP code at the center of your service radius. Usually your shop, home base, or main dispatch location.

**How Rivet uses it:** Distance from this ZIP is calculated for every customer ZIP in radius mode. Required when mode is `'radius'`.

**How to explain it:** "This is where you're based. Every customer ZIP gets checked against how far it is from here."

**Key:** `centerZip` (string — five-digit ZIP)

---

### radiusMiles
**What it is:** How many miles out from your center ZIP you will travel for jobs.

**How Rivet uses it:** Customer ZIPs whose centroid falls beyond this distance are rejected with the out-of-area message.

**How to explain it:** "Set this to the realistic max you'll drive one-way. If you won't do jobs more than 45 miles out, set it to 45."

**Typical range:** 15–75 miles depending on market density.
**Key:** `radiusMiles` (number, miles)

---

### serviceableZips
**What it is:** The list of ZIP codes you actively service (ZIP list mode only).

**How Rivet uses it:** Customers in ZIPs on this list can submit requests. Everyone else gets the out-of-area message.

**How to explain it:** "In ZIP list mode, only customers in these ZIPs can book. Radius mode replaces this with the automatic circle."

**Key:** `serviceableZips` (array of ZIP strings) — use `addServiceableZips` / `removeServiceableZips` in `update_service_area`

---

### excludedZips
**What it is:** ZIPs that are permanently blocked, even if they fall inside the radius or serviceable list.

**How Rivet uses it:** A hard block. Use for areas that are logistically impractical — a ZIP technically in range but across a river or in traffic-heavy territory.

**How to explain it:** "Even if a ZIP is inside your radius, you can exclude it completely. Customers there get rejected no matter what."

**Key:** `excludedZips` (array) — use `addExcludedZips` / `removeExcludedZips`

---

### unavailableZips
**What it is:** ZIPs that are temporarily paused. Customers see "we're not currently servicing your area - check back soon" instead of a flat rejection.

**How Rivet uses it:** A softer block. Good for seasonal coverage gaps or areas where you're temporarily at capacity.

**How to explain it:** "Use unavailable instead of excluded when you plan to come back to that area. The message customers see is friendlier."

**Key:** `unavailableZips` (array) - use `addUnavailableZips` / `removeUnavailableZips`

---

## Integrations

Payments settings live in Settings, Integrations. The screen is titled Payments.

### What Rivet controls vs what Stripe controls

Customer charges are direct charges on the contractor's connected Stripe account. The money lands in their Stripe balance, not in a Rivet account. Rivet keeps 1% of each charge as an application fee. Stripe's own card fee (about 2.9% + 30¢) also comes out of that same Stripe balance. Rivet does not set Stripe's processing rate.

Connecting Stripe is the whole billing setup. There is no second payment method to add in Rivet, and they do not need to turn on Apple Pay or anything else for Rivet to bill. Customer payments and Rivet's fee both run through the connected account.

Each month Stripe emails them a billing breakdown. It shows the 1% already collected that month. If that was under $99, the email is an invoice for the difference, due in 7 days, from the Rivet platform Stripe account. The line reads as the $99 minimum less the transaction fees already collected. If the 1% already covered $99, nothing else is billed. That email is Rivet's fee, not a customer job invoice, and they cannot restyle it from their own Stripe invoice template.

**Rivet controls these. They are in Settings, Integrations, and the agent can read and update them:**

- Connecting or disconnecting Stripe. Connect sends the contractor to Stripe to verify their business. Rivet cannot finish Stripe's identity checks for them.
- Require a deposit before a customer can accept an estimate (`requireDeposit`).
- Deposit percentage of the quoted price (`depositPercent`). The rest is billed after the work with Send Invoice, which charges only the remaining balance.
- Card-fee markup (`ccFeeMarkupEnabled`, `ccFeeMarkupPercent`). This raises the price the customer sees on the estimate so the contractor can cover Stripe's processing fee. It does not change what Stripe actually charges.
- The estimate email, the quote page, and the Send Invoice payment link. Rivet writes those. They are not Stripe invoice templates.

**Stripe controls these. They are in the contractor's own Stripe Dashboard (dashboard.stripe.com), on the account they connected. Rivet has no toggle and cannot change them:**

- Payment methods, only if they ask. Apple Pay, Google Pay, Link, cards, and bank payments are toggles under Settings, Payment methods. They do not need to change these. Connecting Stripe is enough for Rivet billing. Checkout shows whatever that account already has turned on.
- Invoice template. Layout, footer, memo, and custom fields for invoices created in Stripe are under Settings, Invoices (Invoice template). That template does not change the Rivet estimate email.
- Checkout and receipt branding. Logo, icon, and colors are under Settings, Branding. Receipt emails are Stripe's, turned on in the same Stripe settings.
- Bank account, payout schedule, and when funds leave Stripe for their bank.
- Refunds and disputes. Issue those in the Stripe Dashboard. Rivet has no refund button.
- Statement descriptor (the name on the customer's card statement).
- Tax, fraud rules, and saved customer cards inside Stripe.

When a contractor asks for one of the Stripe items, tell them to open their Stripe Dashboard and name the settings area. Do not offer to change it from Rivet, and do not open Integrations as if the toggle is there.

### stripeEnabled
**What it is:** Whether Stripe payment collection is enabled for this business.

**How Rivet uses it:** When enabled, quotes can collect deposits from customers via credit card. When disabled, quotes are simple email-based acceptance with no payment collection.

**Key:** `stripeEnabled` (boolean)

---

### requireDeposit
**What it is:** Whether customers must pay a deposit to accept a quote.

**How Rivet uses it:** When enabled, the customer-facing quote page shows a Stripe payment form. The job moves to "approved" only after the deposit is paid. When disabled, customers can accept quotes with one click.

**Key:** `requireDeposit` (boolean)

---

### depositPercent
**What it is:** What percentage of the quoted price is required as an upfront deposit.

**How Rivet uses it:** Applied to the customer-facing price when creating the payment intent. Remaining balance is due after service.

**Typical range:** 25% to 50%.

**Key:** `depositPercent` (number, percent - e.g. 50 for 50%)

---

### ccFeeMarkupEnabled
**What it is:** Whether to automatically add credit card processing fees to customer-facing quotes.

**How Rivet uses it:** When a quote is sent, the customer-facing price is increased by the markup percentage. The contractor's internal price stays the same, so their margin is protected from card fees.

**Key:** `ccFeeMarkupEnabled` (boolean)

---

### ccFeeMarkupPercent
**What it is:** The percentage added to quotes to cover credit card processing fees.

**How Rivet uses it:** Applied when sending a quote. E.g., contractor's price is $280, markup is 3%, customer sees $288.40.

**Typical range:** 2.9% to 3.5% depending on Stripe plan.

**Key:** `ccFeeMarkupPercent` (number, percent - e.g. 3 for 3%)
