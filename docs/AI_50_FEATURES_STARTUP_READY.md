# Cluck & Crust AI 50 Features: Unique Startup Ready

Positioning: **Bengaluru chicken QSR with an AI operating system**.
Not only ordering. AI helps customer decide, kitchen prep, rider dispatch,
owner control, accounting discipline and franchise expansion.

## Live in this build

- Web app page: `#/ai-lab` AI Startup Lab
- Backend APIs: `/api/ai/features`, recommend, combo, forecast, pricing,
  sentiment, chat, inventory, churn, CEO brief
- Streamlit local mode: same AI APIs answered in browser
- Demo engines are explainable scoring v1. Production upgrade: trained
  models and LLM calls behind the same API contracts.

## 50 features

### Customer Experience

#### AI01 AI Taste Profile (MVP)
- **User:** Customer
- **Problem:** Menu feels same for everyone
- **AI logic:** Build spice, veg, budget and category affinity from orders and wishlist
- **Inputs:** Taste, budget, spice, veg preference, order history, cart, location
- **Outputs:** Ranked dishes, combo, offer, ETA, next best action
- **Screen:** AI Startup Lab + Menu + Checkout
- **API:** `/api/ai/recommend`
- **Data needed:** Products, orders, reviews, wishlist, loyalty
- **Revenue impact:** Higher repeat orders
- **Status:** Live demo engine
- **Test:** Call /api/ai/recommend and verify explainable score, reason and action

#### AI02 Smart Dish Recommendation (MVP)
- **User:** Customer
- **Problem:** Customer cannot decide quickly
- **AI logic:** Score dishes by taste fit, rating, bestseller, budget and stock
- **Inputs:** Taste, budget, spice, veg preference, order history, cart, location
- **Outputs:** Ranked dishes, combo, offer, ETA, next best action
- **Screen:** AI Startup Lab + Menu + Checkout
- **API:** `/api/ai/recommend`
- **Data needed:** Products, orders, reviews, wishlist, loyalty
- **Revenue impact:** Higher conversion
- **Status:** Live demo engine
- **Test:** Call /api/ai/recommend and verify explainable score, reason and action

#### AI03 AI Combo Builder (MVP)
- **User:** Family customer
- **Problem:** Family order maths is confusing
- **AI logic:** Greedy basket builder across main, side, drink and dessert within budget
- **Inputs:** Taste, budget, spice, veg preference, order history, cart, location
- **Outputs:** Ranked dishes, combo, offer, ETA, next best action
- **Screen:** AI Startup Lab + Menu + Checkout
- **API:** `/api/ai/combo`
- **Data needed:** Products, orders, reviews, wishlist, loyalty
- **Revenue impact:** Higher basket value
- **Status:** Live demo engine
- **Test:** Call /api/ai/combo and verify explainable score, reason and action

#### AI04 Voice Ordering Assistant (Phase 2)
- **User:** Busy customer
- **Problem:** Typing a full order is slow
- **AI logic:** Intent parser converts spoken-style text into cart suggestions
- **Inputs:** Taste, budget, spice, veg preference, order history, cart, location
- **Outputs:** Ranked dishes, combo, offer, ETA, next best action
- **Screen:** AI Startup Lab + Menu + Checkout
- **API:** `/api/ai/chat`
- **Data needed:** Products, orders, reviews, wishlist, loyalty
- **Revenue impact:** Faster ordering
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/chat and verify explainable score, reason and action

#### AI05 AI Chat Concierge (MVP)
- **User:** Customer
- **Problem:** Support questions block ordering
- **AI logic:** Intent routing for offers, tracking, reservation, veg, spicy and family help
- **Inputs:** Taste, budget, spice, veg preference, order history, cart, location
- **Outputs:** Ranked dishes, combo, offer, ETA, next best action
- **Screen:** AI Startup Lab + Menu + Checkout
- **API:** `/api/ai/chat`
- **Data needed:** Products, orders, reviews, wishlist, loyalty
- **Revenue impact:** Lower support load
- **Status:** Live demo engine
- **Test:** Call /api/ai/chat and verify explainable score, reason and action

#### AI06 Personalized Offer Engine (MVP)
- **User:** Customer
- **Problem:** Same coupon for all wastes margin
- **AI logic:** Offer depth based on churn risk, basket size and loyalty tier
- **Inputs:** Taste, budget, spice, veg preference, order history, cart, location
- **Outputs:** Ranked dishes, combo, offer, ETA, next best action
- **Screen:** AI Startup Lab + Menu + Checkout
- **API:** `/api/ai/churn`
- **Data needed:** Products, orders, reviews, wishlist, loyalty
- **Revenue impact:** Better coupon ROI
- **Status:** Live demo engine
- **Test:** Call /api/ai/churn and verify explainable score, reason and action

#### AI07 Smart Search Synonyms (MVP)
- **User:** Customer
- **Problem:** Search fails for local words
- **AI logic:** Synonym map for peri, bucket, kids, veg, shake and spicy intent
- **Inputs:** Taste, budget, spice, veg preference, order history, cart, location
- **Outputs:** Ranked dishes, combo, offer, ETA, next best action
- **Screen:** AI Startup Lab + Menu + Checkout
- **API:** `/api/ai/chat`
- **Data needed:** Products, orders, reviews, wishlist, loyalty
- **Revenue impact:** More menu discovery
- **Status:** Live demo engine
- **Test:** Call /api/ai/chat and verify explainable score, reason and action

#### AI08 Allergen and Veg Guard (MVP)
- **User:** Health-conscious customer
- **Problem:** Veg and spice mistakes reduce trust
- **AI logic:** Hard filters plus warning labels before checkout
- **Inputs:** Taste, budget, spice, veg preference, order history, cart, location
- **Outputs:** Ranked dishes, combo, offer, ETA, next best action
- **Screen:** AI Startup Lab + Menu + Checkout
- **API:** `/api/ai/recommend`
- **Data needed:** Products, orders, reviews, wishlist, loyalty
- **Revenue impact:** Trust and safety
- **Status:** Live demo engine
- **Test:** Call /api/ai/recommend and verify explainable score, reason and action

#### AI09 Nutrition and Calorie Coach (Phase 2)
- **User:** Fitness customer
- **Problem:** No guidance for lighter meals
- **AI logic:** Estimate calorie band and suggest grilled, salad and cooler swaps
- **Inputs:** Taste, budget, spice, veg preference, order history, cart, location
- **Outputs:** Ranked dishes, combo, offer, ETA, next best action
- **Screen:** AI Startup Lab + Menu + Checkout
- **API:** `/api/ai/recommend`
- **Data needed:** Products, orders, reviews, wishlist, loyalty
- **Revenue impact:** New customer segment
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/recommend and verify explainable score, reason and action

#### AI10 Reorder Prediction (Phase 2)
- **User:** Repeat customer
- **Problem:** Customer forgets usual order
- **AI logic:** Predict next order day from recency and frequency
- **Inputs:** Taste, budget, spice, veg preference, order history, cart, location
- **Outputs:** Ranked dishes, combo, offer, ETA, next best action
- **Screen:** AI Startup Lab + Menu + Checkout
- **API:** `/api/ai/churn`
- **Data needed:** Products, orders, reviews, wishlist, loyalty
- **Revenue impact:** Repeat revenue
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/churn and verify explainable score, reason and action

### Kitchen Operations

#### AI11 Demand Forecast by Hour (MVP)
- **User:** Kitchen lead
- **Problem:** Prep is guesswork
- **AI logic:** Base orders adjusted by weekend, payday, weather and outlet
- **Inputs:** Orders by hour, stock, prep time, outlet, weather, day type
- **Outputs:** Prep plan, reorder qty, queue order, wastage risk
- **Screen:** AI Startup Lab + Admin + Kitchen Board
- **API:** `/api/ai/forecast`
- **Data needed:** Orders, inventory, products, reservations
- **Revenue impact:** Less wastage
- **Status:** Live demo engine
- **Test:** Call /api/ai/forecast and verify explainable score, reason and action

#### AI12 Smart Prep Planner (MVP)
- **User:** Kitchen lead
- **Problem:** Fryer rush causes delay
- **AI logic:** Convert forecast into pieces, burgers, wings and fries prep batches
- **Inputs:** Orders by hour, stock, prep time, outlet, weather, day type
- **Outputs:** Prep plan, reorder qty, queue order, wastage risk
- **Screen:** AI Startup Lab + Admin + Kitchen Board
- **API:** `/api/ai/forecast`
- **Data needed:** Orders, inventory, products, reservations
- **Revenue impact:** Faster kitchen
- **Status:** Live demo engine
- **Test:** Call /api/ai/forecast and verify explainable score, reason and action

#### AI13 Fryer Load Balancer (Phase 2)
- **User:** Kitchen lead
- **Problem:** One station overloads
- **AI logic:** Queue scoring by prep time, order age and promised ETA
- **Inputs:** Orders by hour, stock, prep time, outlet, weather, day type
- **Outputs:** Prep plan, reorder qty, queue order, wastage risk
- **Screen:** AI Startup Lab + Admin + Kitchen Board
- **API:** `/api/ai/forecast`
- **Data needed:** Orders, inventory, products, reservations
- **Revenue impact:** Lower ETA breach
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/forecast and verify explainable score, reason and action

#### AI14 Stockout Predictor (MVP)
- **User:** Owner
- **Problem:** Popular item goes out of stock
- **AI logic:** Days of cover from stock and daily sales with lead-time risk
- **Inputs:** Orders by hour, stock, prep time, outlet, weather, day type
- **Outputs:** Prep plan, reorder qty, queue order, wastage risk
- **Screen:** AI Startup Lab + Admin + Kitchen Board
- **API:** `/api/ai/inventory`
- **Data needed:** Orders, inventory, products, reservations
- **Revenue impact:** Protected sales
- **Status:** Live demo engine
- **Test:** Call /api/ai/inventory and verify explainable score, reason and action

#### AI15 Wastage Reducer (MVP)
- **User:** Owner
- **Problem:** End-of-day waste eats profit
- **AI logic:** Flag slow stock and suggest combo push before expiry band
- **Inputs:** Orders by hour, stock, prep time, outlet, weather, day type
- **Outputs:** Prep plan, reorder qty, queue order, wastage risk
- **Screen:** AI Startup Lab + Admin + Kitchen Board
- **API:** `/api/ai/inventory`
- **Data needed:** Orders, inventory, products, reservations
- **Revenue impact:** Margin protection
- **Status:** Live demo engine
- **Test:** Call /api/ai/inventory and verify explainable score, reason and action

#### AI16 Recipe Cost Optimizer (Phase 2)
- **User:** Owner
- **Problem:** Food cost drifts silently
- **AI logic:** Compare price, portion and add-on attach rate to protect margin
- **Inputs:** Orders by hour, stock, prep time, outlet, weather, day type
- **Outputs:** Prep plan, reorder qty, queue order, wastage risk
- **Screen:** AI Startup Lab + Admin + Kitchen Board
- **API:** `/api/ai/pricing`
- **Data needed:** Orders, inventory, products, reservations
- **Revenue impact:** Better gross margin
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/pricing and verify explainable score, reason and action

#### AI17 Quality Photo Check (Scale)
- **User:** Kitchen lead
- **Problem:** Crust colour varies by batch
- **AI logic:** Photo checklist score for colour, portion and packing completeness
- **Inputs:** Orders by hour, stock, prep time, outlet, weather, day type
- **Outputs:** Prep plan, reorder qty, queue order, wastage risk
- **Screen:** AI Startup Lab + Admin + Kitchen Board
- **API:** `/api/ai/sentiment`
- **Data needed:** Orders, inventory, products, reservations
- **Revenue impact:** Consistent quality
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/sentiment and verify explainable score, reason and action

#### AI18 Kitchen Queue Prioritizer (MVP)
- **User:** Kitchen lead
- **Problem:** Old orders get buried
- **AI logic:** Priority score from age, fulfilment type and item complexity
- **Inputs:** Orders by hour, stock, prep time, outlet, weather, day type
- **Outputs:** Prep plan, reorder qty, queue order, wastage risk
- **Screen:** AI Startup Lab + Admin + Kitchen Board
- **API:** `/api/ai/forecast`
- **Data needed:** Orders, inventory, products, reservations
- **Revenue impact:** On-time orders
- **Status:** Live demo engine
- **Test:** Call /api/ai/forecast and verify explainable score, reason and action

#### AI19 Staff Roster AI (Phase 2)
- **User:** Manager
- **Problem:** Staffing mismatch at peak
- **AI logic:** Forecast orders per hour converted into counter, fryer and packing staff
- **Inputs:** Orders by hour, stock, prep time, outlet, weather, day type
- **Outputs:** Prep plan, reorder qty, queue order, wastage risk
- **Screen:** AI Startup Lab + Admin + Kitchen Board
- **API:** `/api/ai/forecast`
- **Data needed:** Orders, inventory, products, reservations
- **Revenue impact:** Lower labour waste
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/forecast and verify explainable score, reason and action

#### AI20 Equipment Maintenance Predictor (Scale)
- **User:** Owner
- **Problem:** Fryer failure stops sales
- **AI logic:** Usage cycles and delay signals create maintenance risk score
- **Inputs:** Orders by hour, stock, prep time, outlet, weather, day type
- **Outputs:** Prep plan, reorder qty, queue order, wastage risk
- **Screen:** AI Startup Lab + Admin + Kitchen Board
- **API:** `/api/ai/inventory`
- **Data needed:** Orders, inventory, products, reservations
- **Revenue impact:** Less downtime
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/inventory and verify explainable score, reason and action

### Delivery & Logistics

#### AI21 Rider Assignment AI (Phase 2)
- **User:** Dispatcher
- **Problem:** Wrong rider gets far order
- **AI logic:** Score rider by zone fit, current load and promised time
- **Inputs:** Order zone, rider load, distance, traffic band, promised time
- **Outputs:** Rider choice, batch plan, delay risk, route priority
- **Screen:** AI Startup Lab + Tracking + Admin
- **API:** `/api/ai/forecast`
- **Data needed:** Orders, outlets, tracking status, customer address zone
- **Revenue impact:** Faster delivery
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/forecast and verify explainable score, reason and action

#### AI22 Route Batching Optimizer (Phase 2)
- **User:** Dispatcher
- **Problem:** Single-order trips waste fuel
- **AI logic:** Batch same-zone orders inside a time window
- **Inputs:** Order zone, rider load, distance, traffic band, promised time
- **Outputs:** Rider choice, batch plan, delay risk, route priority
- **Screen:** AI Startup Lab + Tracking + Admin
- **API:** `/api/ai/forecast`
- **Data needed:** Orders, outlets, tracking status, customer address zone
- **Revenue impact:** Lower delivery cost
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/forecast and verify explainable score, reason and action

#### AI23 Delivery Delay Predictor (MVP)
- **User:** Customer
- **Problem:** ETA surprises cause complaints
- **AI logic:** Delay risk from kitchen queue, distance band and weather
- **Inputs:** Order zone, rider load, distance, traffic band, promised time
- **Outputs:** Rider choice, batch plan, delay risk, route priority
- **Screen:** AI Startup Lab + Tracking + Admin
- **API:** `/api/ai/forecast`
- **Data needed:** Orders, outlets, tracking status, customer address zone
- **Revenue impact:** Trust and ratings
- **Status:** Live demo engine
- **Test:** Call /api/ai/forecast and verify explainable score, reason and action

#### AI24 Zone Heatmap (Phase 2)
- **User:** Owner
- **Problem:** Marketing spend is blind
- **AI logic:** Order density by locality and time band
- **Inputs:** Order zone, rider load, distance, traffic band, promised time
- **Outputs:** Rider choice, batch plan, delay risk, route priority
- **Screen:** AI Startup Lab + Tracking + Admin
- **API:** `/api/ai/ceo-brief`
- **Data needed:** Orders, outlets, tracking status, customer address zone
- **Revenue impact:** Smarter local ads
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/ceo-brief and verify explainable score, reason and action

#### AI25 Address Cleaner (MVP)
- **User:** Customer
- **Problem:** Incomplete address delays rider
- **AI logic:** Detect missing landmark, pincode and phone quality
- **Inputs:** Order zone, rider load, distance, traffic band, promised time
- **Outputs:** Rider choice, batch plan, delay risk, route priority
- **Screen:** AI Startup Lab + Tracking + Admin
- **API:** `/api/ai/chat`
- **Data needed:** Orders, outlets, tracking status, customer address zone
- **Revenue impact:** Fewer failed deliveries
- **Status:** Live demo engine
- **Test:** Call /api/ai/chat and verify explainable score, reason and action

#### AI26 Fake Order Risk Check (Phase 2)
- **User:** Owner
- **Problem:** COD abuse and prank orders
- **AI logic:** Risk score from phone pattern, order value and cancel history
- **Inputs:** Order zone, rider load, distance, traffic band, promised time
- **Outputs:** Rider choice, batch plan, delay risk, route priority
- **Screen:** AI Startup Lab + Tracking + Admin
- **API:** `/api/ai/churn`
- **Data needed:** Orders, outlets, tracking status, customer address zone
- **Revenue impact:** Lower loss
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/churn and verify explainable score, reason and action

#### AI27 Carbon Smart Delivery (Scale)
- **User:** Brand
- **Problem:** Delivery emissions are invisible
- **AI logic:** Prefer batching and pickup nudge for nearby orders
- **Inputs:** Order zone, rider load, distance, traffic band, promised time
- **Outputs:** Rider choice, batch plan, delay risk, route priority
- **Screen:** AI Startup Lab + Tracking + Admin
- **API:** `/api/ai/combo`
- **Data needed:** Orders, outlets, tracking status, customer address zone
- **Revenue impact:** Brand differentiation
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/combo and verify explainable score, reason and action

#### AI28 Pickup Time Predictor (MVP)
- **User:** Pickup customer
- **Problem:** Customer arrives before food is ready
- **AI logic:** Prep queue model gives realistic pickup minute
- **Inputs:** Order zone, rider load, distance, traffic band, promised time
- **Outputs:** Rider choice, batch plan, delay risk, route priority
- **Screen:** AI Startup Lab + Tracking + Admin
- **API:** `/api/ai/forecast`
- **Data needed:** Orders, outlets, tracking status, customer address zone
- **Revenue impact:** Better pickup experience
- **Status:** Live demo engine
- **Test:** Call /api/ai/forecast and verify explainable score, reason and action

### Marketing & Growth

#### AI29 Churn Predictor (MVP)
- **User:** Owner
- **Problem:** Customers silently stop ordering
- **AI logic:** Recency, frequency, spend and complaint score
- **Inputs:** Customer recency, frequency, spend, reviews, coupon use, locality
- **Outputs:** Churn score, winback offer, campaign copy, price guardrail
- **Screen:** AI Startup Lab + Offers + Admin
- **API:** `/api/ai/churn`
- **Data needed:** Users, orders, coupons, reviews, loyalty ledger
- **Revenue impact:** Saved repeat revenue
- **Status:** Live demo engine
- **Test:** Call /api/ai/churn and verify explainable score, reason and action

#### AI30 Winback Campaign Generator (MVP)
- **User:** Marketer
- **Problem:** Winback message is generic
- **AI logic:** Generate offer and copy by churn reason and favourite category
- **Inputs:** Customer recency, frequency, spend, reviews, coupon use, locality
- **Outputs:** Churn score, winback offer, campaign copy, price guardrail
- **Screen:** AI Startup Lab + Offers + Admin
- **API:** `/api/ai/churn`
- **Data needed:** Users, orders, coupons, reviews, loyalty ledger
- **Revenue impact:** Reactivation
- **Status:** Live demo engine
- **Test:** Call /api/ai/churn and verify explainable score, reason and action

#### AI31 Coupon Optimizer (MVP)
- **User:** Owner
- **Problem:** Discount depth is guesswork
- **AI logic:** Simulate conversion lift versus margin loss
- **Inputs:** Customer recency, frequency, spend, reviews, coupon use, locality
- **Outputs:** Churn score, winback offer, campaign copy, price guardrail
- **Screen:** AI Startup Lab + Offers + Admin
- **API:** `/api/ai/pricing`
- **Data needed:** Users, orders, coupons, reviews, loyalty ledger
- **Revenue impact:** Coupon ROI
- **Status:** Live demo engine
- **Test:** Call /api/ai/pricing and verify explainable score, reason and action

#### AI32 Dynamic Price Guardrail (Phase 2)
- **User:** Owner
- **Problem:** Peak pricing can anger customers
- **AI logic:** Cap price movement by demand, stock and fairness rule
- **Inputs:** Customer recency, frequency, spend, reviews, coupon use, locality
- **Outputs:** Churn score, winback offer, campaign copy, price guardrail
- **Screen:** AI Startup Lab + Offers + Admin
- **API:** `/api/ai/pricing`
- **Data needed:** Users, orders, coupons, reviews, loyalty ledger
- **Revenue impact:** Peak revenue safely
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/pricing and verify explainable score, reason and action

#### AI33 Review Sentiment Miner (MVP)
- **User:** Owner
- **Problem:** Reviews hide root cause
- **AI logic:** Aspect sentiment for taste, delivery, price and hygiene
- **Inputs:** Customer recency, frequency, spend, reviews, coupon use, locality
- **Outputs:** Churn score, winback offer, campaign copy, price guardrail
- **Screen:** AI Startup Lab + Offers + Admin
- **API:** `/api/ai/sentiment`
- **Data needed:** Users, orders, coupons, reviews, loyalty ledger
- **Revenue impact:** Faster fixes
- **Status:** Live demo engine
- **Test:** Call /api/ai/sentiment and verify explainable score, reason and action

#### AI34 Social Content Generator (Phase 2)
- **User:** Marketer
- **Problem:** Daily posting takes time
- **AI logic:** Generate caption hooks from bestseller, weather and offer
- **Inputs:** Customer recency, frequency, spend, reviews, coupon use, locality
- **Outputs:** Churn score, winback offer, campaign copy, price guardrail
- **Screen:** AI Startup Lab + Offers + Admin
- **API:** `/api/ai/chat`
- **Data needed:** Users, orders, coupons, reviews, loyalty ledger
- **Revenue impact:** More organic reach
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/chat and verify explainable score, reason and action

#### AI35 Referral Predictor (Phase 2)
- **User:** Marketer
- **Problem:** Referral ask timing is random
- **AI logic:** Ask after high rating, repeat order or family feast
- **Inputs:** Customer recency, frequency, spend, reviews, coupon use, locality
- **Outputs:** Churn score, winback offer, campaign copy, price guardrail
- **Screen:** AI Startup Lab + Offers + Admin
- **API:** `/api/ai/churn`
- **Data needed:** Users, orders, coupons, reviews, loyalty ledger
- **Revenue impact:** Lower acquisition cost
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/churn and verify explainable score, reason and action

#### AI36 A/B Test Advisor (Scale)
- **User:** Founder
- **Problem:** Experiments lack decision rule
- **AI logic:** Suggest sample size, metric and stop rule for offer tests
- **Inputs:** Customer recency, frequency, spend, reviews, coupon use, locality
- **Outputs:** Churn score, winback offer, campaign copy, price guardrail
- **Screen:** AI Startup Lab + Offers + Admin
- **API:** `/api/ai/ceo-brief`
- **Data needed:** Users, orders, coupons, reviews, loyalty ledger
- **Revenue impact:** Faster learning
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/ceo-brief and verify explainable score, reason and action

#### AI37 Locality Expansion Scorer (Scale)
- **User:** Founder
- **Problem:** New outlet location is risky
- **AI logic:** Score population, offices, colleges, rent band and competitor density
- **Inputs:** Customer recency, frequency, spend, reviews, coupon use, locality
- **Outputs:** Churn score, winback offer, campaign copy, price guardrail
- **Screen:** AI Startup Lab + Offers + Admin
- **API:** `/api/ai/ceo-brief`
- **Data needed:** Users, orders, coupons, reviews, loyalty ledger
- **Revenue impact:** Better expansion
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/ceo-brief and verify explainable score, reason and action

#### AI38 Festival Campaign Planner (Phase 2)
- **User:** Marketer
- **Problem:** Festival demand is missed
- **AI logic:** Calendar-aware combo, stock and staffing plan
- **Inputs:** Customer recency, frequency, spend, reviews, coupon use, locality
- **Outputs:** Churn score, winback offer, campaign copy, price guardrail
- **Screen:** AI Startup Lab + Offers + Admin
- **API:** `/api/ai/forecast`
- **Data needed:** Users, orders, coupons, reviews, loyalty ledger
- **Revenue impact:** Seasonal revenue
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/forecast and verify explainable score, reason and action

### Business Intelligence

#### AI39 Revenue Forecast (MVP)
- **User:** Founder
- **Problem:** Cash planning is reactive
- **AI logic:** Forecast revenue from base orders, day type and average order value
- **Inputs:** Revenue, cost band, menu mix, stock, outlet KPI, cashflow dates
- **Outputs:** Forecast, margin action, CEO brief, expansion score
- **Screen:** AI Startup Lab + Admin Dashboard
- **API:** `/api/ai/forecast`
- **Data needed:** Orders, payments, inventory, customers, settings
- **Revenue impact:** Cash visibility
- **Status:** Live demo engine
- **Test:** Call /api/ai/forecast and verify explainable score, reason and action

#### AI40 Menu Engineering Matrix (MVP)
- **User:** Owner
- **Problem:** Menu has stars and dead items
- **AI logic:** Classify items by popularity and margin band
- **Inputs:** Revenue, cost band, menu mix, stock, outlet KPI, cashflow dates
- **Outputs:** Forecast, margin action, CEO brief, expansion score
- **Screen:** AI Startup Lab + Admin Dashboard
- **API:** `/api/ai/ceo-brief`
- **Data needed:** Orders, payments, inventory, customers, settings
- **Revenue impact:** Menu profit
- **Status:** Live demo engine
- **Test:** Call /api/ai/ceo-brief and verify explainable score, reason and action

#### AI41 Competitor Price Watch (Phase 2)
- **User:** Founder
- **Problem:** Price position is unclear
- **AI logic:** Track rival price bands and suggest safe response
- **Inputs:** Revenue, cost band, menu mix, stock, outlet KPI, cashflow dates
- **Outputs:** Forecast, margin action, CEO brief, expansion score
- **Screen:** AI Startup Lab + Admin Dashboard
- **API:** `/api/ai/pricing`
- **Data needed:** Orders, payments, inventory, customers, settings
- **Revenue impact:** Pricing confidence
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/pricing and verify explainable score, reason and action

#### AI42 Supplier Price Predictor (Scale)
- **User:** Owner
- **Problem:** Chicken and oil price shocks
- **AI logic:** Trend score for purchase timing and buffer stock
- **Inputs:** Revenue, cost band, menu mix, stock, outlet KPI, cashflow dates
- **Outputs:** Forecast, margin action, CEO brief, expansion score
- **Screen:** AI Startup Lab + Admin Dashboard
- **API:** `/api/ai/inventory`
- **Data needed:** Orders, payments, inventory, customers, settings
- **Revenue impact:** Cost control
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/inventory and verify explainable score, reason and action

#### AI43 Cashflow Forecast (Phase 2)
- **User:** Founder
- **Problem:** Salary, rent and supplier dates clash
- **AI logic:** Project inflows and outflows by week
- **Inputs:** Revenue, cost band, menu mix, stock, outlet KPI, cashflow dates
- **Outputs:** Forecast, margin action, CEO brief, expansion score
- **Screen:** AI Startup Lab + Admin Dashboard
- **API:** `/api/ai/ceo-brief`
- **Data needed:** Orders, payments, inventory, customers, settings
- **Revenue impact:** No cash surprise
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/ceo-brief and verify explainable score, reason and action

#### AI44 GST Anomaly Checker (MVP)
- **User:** Accountant
- **Problem:** GST mismatch risk
- **AI logic:** Compare taxable sales, GST collected and payment mode totals
- **Inputs:** Revenue, cost band, menu mix, stock, outlet KPI, cashflow dates
- **Outputs:** Forecast, margin action, CEO brief, expansion score
- **Screen:** AI Startup Lab + Admin Dashboard
- **API:** `/api/ai/ceo-brief`
- **Data needed:** Orders, payments, inventory, customers, settings
- **Revenue impact:** Compliance safety
- **Status:** Live demo engine
- **Test:** Call /api/ai/ceo-brief and verify explainable score, reason and action

#### AI45 Accounting Auto-Categorize (Phase 2)
- **User:** Accountant
- **Problem:** Manual expense entry is slow
- **AI logic:** Classify expenses into food cost, rent, salary, delivery and marketing
- **Inputs:** Revenue, cost band, menu mix, stock, outlet KPI, cashflow dates
- **Outputs:** Forecast, margin action, CEO brief, expansion score
- **Screen:** AI Startup Lab + Admin Dashboard
- **API:** `/api/ai/chat`
- **Data needed:** Orders, payments, inventory, customers, settings
- **Revenue impact:** Accounting speed
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/chat and verify explainable score, reason and action

#### AI46 Investor KPI Narrator (Phase 2)
- **User:** Founder
- **Problem:** Investor update takes hours
- **AI logic:** Convert KPI movement into plain-English story and risks
- **Inputs:** Revenue, cost band, menu mix, stock, outlet KPI, cashflow dates
- **Outputs:** Forecast, margin action, CEO brief, expansion score
- **Screen:** AI Startup Lab + Admin Dashboard
- **API:** `/api/ai/ceo-brief`
- **Data needed:** Orders, payments, inventory, customers, settings
- **Revenue impact:** Fundraising readiness
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/ceo-brief and verify explainable score, reason and action

#### AI47 Franchise Readiness Score (Scale)
- **User:** Founder
- **Problem:** Franchise sale before system maturity
- **AI logic:** Score SOP, margin, repeat rate, training and supply chain
- **Inputs:** Revenue, cost band, menu mix, stock, outlet KPI, cashflow dates
- **Outputs:** Forecast, margin action, CEO brief, expansion score
- **Screen:** AI Startup Lab + Admin Dashboard
- **API:** `/api/ai/ceo-brief`
- **Data needed:** Orders, payments, inventory, customers, settings
- **Revenue impact:** Franchise revenue
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/ceo-brief and verify explainable score, reason and action

#### AI48 Site Selection AI (Scale)
- **User:** Founder
- **Problem:** Wrong location kills outlet
- **AI logic:** Weighted score for demand, rent, visibility and delivery radius
- **Inputs:** Revenue, cost band, menu mix, stock, outlet KPI, cashflow dates
- **Outputs:** Forecast, margin action, CEO brief, expansion score
- **Screen:** AI Startup Lab + Admin Dashboard
- **API:** `/api/ai/ceo-brief`
- **Data needed:** Orders, payments, inventory, customers, settings
- **Revenue impact:** Expansion success
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/ceo-brief and verify explainable score, reason and action

#### AI49 Customer LTV Predictor (Phase 2)
- **User:** Founder
- **Problem:** Acquisition budget is unclear
- **AI logic:** Predict lifetime value from frequency, spend and churn risk
- **Inputs:** Revenue, cost band, menu mix, stock, outlet KPI, cashflow dates
- **Outputs:** Forecast, margin action, CEO brief, expansion score
- **Screen:** AI Startup Lab + Admin Dashboard
- **API:** `/api/ai/churn`
- **Data needed:** Orders, payments, inventory, customers, settings
- **Revenue impact:** Smarter ad spend
- **Status:** Demo logic + roadmap
- **Test:** Call /api/ai/churn and verify explainable score, reason and action

#### AI50 AI CEO Daily Brief (MVP)
- **User:** Founder
- **Problem:** Owner checks 10 screens daily
- **AI logic:** One brief: sales, risk, stock, reviews, churn and 3 actions
- **Inputs:** Revenue, cost band, menu mix, stock, outlet KPI, cashflow dates
- **Outputs:** Forecast, margin action, CEO brief, expansion score
- **Screen:** AI Startup Lab + Admin Dashboard
- **API:** `/api/ai/ceo-brief`
- **Data needed:** Orders, payments, inventory, customers, settings
- **Revenue impact:** Owner control
- **Status:** Live demo engine
- **Test:** Call /api/ai/ceo-brief and verify explainable score, reason and action

## 90-day startup roadmap

| Phase | Days | Focus | Exit proof |
|---|---:|---|---|
| MVP sell | 1-30 | AI recommend, combo, forecast, churn, CEO brief | 100 orders, repeat rate tracked |
| Operations | 31-60 | Inventory, queue, sentiment, coupon optimizer | Wastage and ETA breach down |
| Growth | 61-90 | Winback, locality scorer, franchise score | Second outlet or franchise lead pipeline |

## Monetization

- Own outlets: higher basket, repeat rate, lower waste.
- Franchise: AI dashboard as franchise operating system fee.
- SaaS later: sell AI Lab to small QSR brands per outlet per month.
- Data moat: taste profile, locality demand, prep and churn signals.
