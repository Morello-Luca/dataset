# Android Meal Planning & Grocery App — Product Specification

**Working title:** PantryWeek  
**Platform:** Android (phone-first)  
**Document type:** Product requirements and implementation brief  
**Status:** Initial product definition

---

## 1. Product overview

PantryWeek is an Android app that helps a person or household plan a week of meals around their dietary needs, nutrition goals, preferred supermarkets, and available grocery budget. It creates a practical weekly meal plan, estimates the cost of the ingredients at selected nearby stores, and combines the ingredients from all selected recipes into one organized shopping list.

Users can build a personal recipe collection by importing recipes from websites and supported social-media links, scanning cookbook pages or recipe cards, or entering recipes manually. The app can also organize meals into a meal-prep schedule, calculate nutrition information, and share plans and shopping lists with household members.

The product should be designed for different markets. For example, a user in Japan might select Costco, Kasumi, York-Benimaru, or other nearby supermarkets. Online grocery ordering is a separate, market-dependent capability; the initial requirement is to support ordering in the United States where retailer integrations are available.

### Product promise

> Plan meals for the week, shop at the stores you choose, stay within your budget, and avoid having to create the grocery list yourself.

## 2. Goals

1. Generate useful weekly meal plans that respect a user's budget, diet, allergies, nutrition targets, appliances, and food preferences.
2. Let users choose one or more supermarkets and prioritize recipes based on ingredient availability and estimated cost at those stores.
3. Automatically create one consolidated grocery list from the weekly plan, combining duplicate ingredients and quantities where it is safe to do so.
4. Make it easy to save recipes from the web, supported social platforms, and physical recipe pages.
5. Support meal preparation in batches, including plans that reuse prepared meals for up to five days.
6. Allow household members to collaborate on meal plans, recipes, and shopping lists.
7. Keep the app useful even when exact store prices, stock levels, or online ordering integrations are unavailable.

## 3. Product principles

- **Budget-aware, not budget-blind:** The plan should estimate the cost of the actual shopping basket, not just assign an arbitrary cost to each meal.
- **Allergy-safe by default:** Declared allergies are hard exclusions, not preferences that the planner can override to meet a budget or calorie target.
- **Transparent estimates:** Show when prices, nutrition values, serving sizes, or ingredient substitutions are estimates.
- **Practical shopping:** Consolidate ingredients without combining items that are materially different (for example, fresh garlic and garlic powder).
- **User control:** Users can lock meals, replace individual recipes, edit quantities, exclude pantry items, and manually adjust the shopping list.
- **Market-aware:** Store discovery, currency, product catalogues, delivery options, and retailer integrations vary by country and must be configurable.
- **Useful without integrations:** Manual store prices, user-entered products, and ordinary checklist shopping must remain available.

## 4. Target users and use cases

### Primary users

- Individuals who want to plan meals and control grocery spending.
- People with specific dietary patterns, allergies, or calorie and macronutrient goals.
- Users who cook at home and want to reduce food waste and repeated shopping-list work.
- Households that coordinate meals and grocery shopping.
- Meal-prep users who cook several portions in one session.

### Main use cases

- “Plan seven days of meals for two people with a fixed weekly grocery budget.”
- “Only use recipes compatible with my allergies and available kitchen appliances.”
- “Prefer Costco and nearby supermarkets, but compare prices with other selected stores.”
- “Use meals that help me reach my daily protein and calorie targets.”
- “Import this recipe and save it in my personal cookbook.”
- “Turn the week's recipes into one shopping list, combining repeated ingredients.”
- “Prepare meals on Sunday and use them for several days.”
- “Share the shopping list with another member of my household.”

## 5. Main application areas

The Android app should be organized around five main destinations:

1. **Home:** Current plan, today's meals, budget progress, and shortcuts.
2. **Weekly Plan:** Calendar-style meal plan with generation and editing controls.
3. **Recipes:** Search, import, scan, save, and organize personal recipes.
4. **Shopping List:** Consolidated ingredients, store grouping, checklist, and ordering options.
5. **Profile & Household:** Diet, allergies, nutrition goals, appliances, stores, preferences, and shared household settings.

A persistent bottom navigation bar is recommended for these destinations. The exact navigation can be adjusted after UX testing.

## 6. Functional requirements

### 6.1 Account setup and user profile

During onboarding, the app should collect only the information needed to create a useful plan. Users should be able to skip optional fields and complete their profile later.

**Profile settings:**

- Country or market and preferred currency.
- Household size and number of servings normally required.
- Preferred units (metric or US customary).
- Dietary pattern, such as omnivore, vegetarian, vegan, pescatarian, Mediterranean, low-carb, keto, or other user-defined preferences.
- Foods liked, disliked, or excluded for non-allergy reasons.
- Allergies and intolerances, including an option to add custom entries.
- Daily calorie target, if desired.
- Daily protein, carbohydrate, and fat targets, if desired.
- Number of meals per day and optional snacks.
- Cooking skill, desired preparation time, and preferred level of recipe complexity.
- Available appliances and equipment, such as oven, microwave, air fryer, rice cooker, pressure cooker, slow cooker, stovetop, blender, and grill.
- Household members and their relevant dietary restrictions.

Users should be able to distinguish between an **allergy**, an **intolerance**, a **dietary restriction**, and a **personal dislike**. These categories should be handled differently by the meal planner.

### 6.2 Location and supermarket selection

The app should let users select supermarkets they regularly shop at and discover other stores in their area.

**Requirements:**

- Ask for location permission only when the user chooses nearby-store discovery.
- Allow manual location entry or postcode/ZIP-code search when location permission is denied.
- Display nearby branches on a map and in a list.
- Let users search for and select retailers by name.
- Support multiple preferred stores, with a user-defined priority or preferred-store order.
- Allow a user to select specific branches where branch-level product availability or prices are supported.
- Save preferred stores for future weekly plans.

**Example retailers:** Costco, Kasumi, York-Benimaru, and other retailers available in the user's market.

The retailer catalogue must be data-driven. Do not hard-code the app to a fixed list of supermarkets.

### 6.3 Weekly meal-plan generation

The central feature is a generator that creates a meal plan for a selected date range, normally seven days.

**User inputs:**

- Start date and plan duration.
- Number of people and servings.
- Meals to plan (breakfast, lunch, dinner, snacks).
- Weekly grocery budget and currency.
- Selected supermarkets or preferred stores.
- Dietary pattern, allergies, intolerances, and food preferences.
- Daily calorie and macro targets, if enabled.
- Available appliances and equipment.
- Maximum preparation and cooking time.
- Meal variety preferences and repeat-meal tolerance.
- Meals or recipes that the user has locked and does not want replaced.
- Pantry items already available at home.
- Optional goals such as high-protein, low-waste, seasonal, or quick meals.

**Generated output:**

- A day-by-day meal plan.
- Recipes and serving quantities for each meal.
- Estimated calories and macronutrients by meal and by day.
- Estimated ingredient cost and total weekly basket cost.
- Store or stores from which the ingredients are expected to be purchased.
- A consolidated grocery list.
- A meal-prep schedule when Meal Prep Mode is enabled.
- Warnings for missing prices, uncertain nutrition values, or unavailable product matches.

**Editing controls:**

- Regenerate the entire plan.
- Regenerate a single day or meal.
- Replace a recipe while keeping the rest of the plan.
- Lock a recipe or day so it is preserved during regeneration.
- Change serving counts and recalculate quantities, nutrition, and cost.
- Move a meal to another day.
- Mark a planned meal as eaten, skipped, or replaced.
- Add a custom meal or manually entered recipe.

The app should explain why a plan or replacement was suggested. For example: “Chosen because it matches your high-protein preference, uses your rice cooker, and has a lower estimated basket cost at your selected store.”

### 6.4 Budget-based planning and cost estimation

The planner should treat the budget as a constraint and optimization target.

**Budget requirements:**

- Support a weekly budget and, optionally, a per-day target.
- Estimate the cost of the shopping basket using available retailer product and price data.
- Prefer ingredients and recipes that keep the complete basket within budget.
- Consider package sizes: the user may need to buy a full package even when a recipe uses only part of it.
- Account for ingredients already in the user's pantry so they are not unnecessarily included in the purchase total.
- Let users set a small budget tolerance or mark the budget as a strict maximum.
- Show the estimated total, remaining budget, and cost per serving.
- Highlight expensive recipes or ingredients that are driving the total.
- Offer lower-cost substitutions where they preserve dietary and allergy constraints.

**Important distinction:** The app should display both the estimated cost of the ingredients consumed by the recipes and the estimated cost of the actual shopping basket when package sizes are known. These values are not necessarily the same.

**Price confidence:** Each price should have a source and, where possible, a last-updated time. If a retailer does not provide reliable price data, the app should label the estimate as approximate or let the user enter a price. It must not present an invented price as a verified store price.

### 6.5 Recipe importing

Users should be able to add recipes without manually retyping all the information.

**Supported import methods:**

1. Paste a recipe webpage URL.
2. Use Android's Share menu to send a supported webpage or link to the app.
3. Import from supported social-media links when the platform makes the recipe content accessible.
4. Photograph a cookbook page, printed recipe, or handwritten recipe card.
5. Enter a recipe manually.

**Recipe extraction should attempt to identify:**

- Recipe title and description.
- Ingredients and quantities.
- Preparation and cooking instructions.
- Number of servings.
- Preparation and cooking time.
- Nutrition information, when available.
- Original source URL, author, and attribution details.
- Recipe image, where permitted and available.

**Import review:** Before saving, users should see an editable preview. The app should flag fields that could not be extracted confidently, rather than silently guessing quantities or instructions.

**Import limitations:** Websites and social platforms differ in what they expose to third-party apps. Some links may only provide a title or preview, and some content may require the user to paste the text or enter the recipe manually. The product should use supported sharing and import mechanisms and respect platform terms and content rights; it should not depend on unrestricted scraping.

### 6.6 Personal cookbooks and recipe management

Users should have a personal recipe library.

**Requirements:**

- Save imported, scanned, and manually created recipes.
- Create named collections, such as “Weeknight dinners,” “Meal prep,” “High protein,” or “Family favorites.”
- Search and filter recipes by ingredient, cuisine, diet, calories, macros, preparation time, appliance, and collection.
- Add personal notes, ratings, tags, and modifications.
- Mark favorite recipes.
- Identify recipes that conflict with a user's current allergy or diet settings.
- Keep the original source information attached to imported recipes.
- Allow recipes to be edited without changing the original source record.

### 6.7 Recipe scanning

The scanning flow should let users photograph one or more pages from a cookbook or recipe card.

**Requirements:**

- Capture an image using the Android camera or select an existing image.
- Crop, rotate, and adjust the image before processing.
- Detect and extract recipe text using on-device or cloud OCR, depending on the implementation and user privacy settings.
- Separate ingredients from instructions where possible.
- Let users correct OCR mistakes and confirm quantities and units.
- Support multi-page recipes.
- Save the original image with the recipe if the user chooses.

OCR output must be treated as a draft. The user must be able to review it before it becomes part of a meal plan.

### 6.8 Nutrition and macro planning

The app should calculate and display nutritional estimates for individual recipes, meals, days, and the complete week.

**Nutrition data:**

- Calories or energy.
- Protein.
- Carbohydrates.
- Fat.
- Optional fiber, sugar, saturated fat, and sodium where reliable data is available.

**Requirements:**

- Let users set daily calorie and macro targets independently.
- Show actual planned values next to targets.
- Display progress by meal and by day.
- Recalculate nutrition when servings or ingredient quantities change.
- Support per-serving and per-recipe totals.
- Identify missing or low-confidence nutrition data.
- Allow users to manually correct nutrition values.
- Avoid presenting estimates as medical or laboratory-grade measurements.

A plan should aim to satisfy user targets, but it should show the difference when exact alignment is not possible under the user's other constraints.

### 6.9 Allergy, intolerance, and dietary safeguards

Allergy handling is a high-priority safety requirement.

- Allergens explicitly declared by the user must be treated as hard exclusions by the planner.
- The app must inspect recipe ingredients and, where product data is available, packaged-food allergen information.
- The app should flag ambiguous ingredients and recipes with incomplete ingredient information.
- Do not automatically substitute an allergen-containing ingredient with another ingredient unless the replacement is checked against the user's restrictions.
- Clearly distinguish “no allergen detected in the available data” from “confirmed allergen-free.”
- Warn users that packaged-food labels, manufacturing cross-contact statements, and ingredient formulations can change and should be checked before consumption.
- Allow household profiles to have different allergies and restrictions. A shared plan should satisfy all selected household members or clearly identify which member cannot eat a particular meal.

Allergy filters must take precedence over budget, convenience, taste preferences, and nutrition optimization.

### 6.10 Meal Prep Mode

Meal Prep Mode helps users prepare multiple portions in one cooking session and use them over several days.

**Requirements:**

- Let users enable meal prep for a selected week or selected recipes.
- Support preparing meals or components in batches.
- Recalculate ingredient quantities for the total number of portions.
- Group tasks into a preparation session, such as washing, chopping, cooking, cooling, portioning, and storing.
- Show which meals are intended for each day.
- Support using prepared meals for up to five days, according to the user's chosen schedule.
- Identify ingredients or components shared by multiple recipes that can be prepared together.
- Produce a preparation checklist and a separate grocery list.
- Let users mark tasks and portions as completed or consumed.

**Food-safety requirement:** The app should not assume that every prepared meal can safely be stored for five days. Storage guidance must be based on the food type and reliable food-safety guidance for the user's market. Where safe storage duration is uncertain, the app should recommend freezing or preparing a later batch rather than presenting five days as universally safe. Storage advice should include refrigeration/freezing distinctions and reheating guidance where appropriate.

### 6.11 Consolidated grocery list

The grocery list is generated from all recipes in the weekly plan.

**Core requirements:**

- Combine duplicate ingredients across recipes.
- Convert compatible units where conversion is reliable (for example, grams to kilograms or milliliters to liters).
- Add quantities together only when the ingredient identity and form are compatible.
- Keep distinct forms separate (for example, fresh basil versus dried basil, or canned tomatoes versus fresh tomatoes).
- Preserve preparation notes where relevant (for example, “2 onions, finely diced”).
- Scale quantities based on the number of servings.
- Exclude items marked as already available in the pantry.
- Allow users to add, edit, remove, and check off items manually.
- Group items by supermarket department or aisle when store data supports it.
- Group or filter items by selected store.
- Show estimated item and basket costs when available.
- Keep manually added items when the meal plan is regenerated, unless the user chooses to remove them.
- Indicate which recipe or recipes require each item.

**Ingredient consolidation logic:**

Each ingredient should be normalized to a canonical ingredient identity, while retaining its original display name and recipe context. Quantities may be merged only when the ingredient identity, state, and unit are compatible. Unit conversion should use ingredient density only when a reliable conversion is available; the app must not assume that one cup has the same weight for every ingredient.

Example:

| Recipe | Ingredient | Quantity |
|---|---|---:|
| Pasta | Onion | 1 |
| Soup | Yellow onion | 2 |
| Curry | Onion | 1 |

The list may consolidate these to **4 onions**, provided the ingredient matching rules identify them as the same ingredient. A separate entry should remain for onion powder.

### 6.12 Grocery ordering in the United States

The app should support online grocery ordering for US users when an eligible retailer or grocery-ordering partner integration is available.

**Requirements:**

- Show ordering options only for supported stores, regions, and delivery or pickup services.
- Match grocery-list ingredients to purchasable products.
- Let users review product substitutions, package sizes, quantities, and prices before checkout.
- Keep unmatched items visible so users can buy them separately.
- Transfer the basket to the retailer or partner checkout flow using an approved integration.
- Clearly identify when checkout, payment, delivery, or order tracking is handled by a third party.

The app should not imply that online ordering is available in Japan or at every US retailer. The feature must be enabled only where a real integration exists. If no integration is available, the app should still provide a store-organized shopping list that can be used manually.

### 6.13 Household sharing

Users should be able to create a household and invite other members.

**Requirements:**

- Create a household with an owner or administrator.
- Generate an invite code or invite link.
- Let another user join using the code or link.
- Share weekly meal plans, saved household recipes, and shopping lists.
- Synchronize checklist changes across members.
- Show who added or checked off an item where practical.
- Support roles such as owner and member.
- Let users leave a household and let owners remove members.
- Provide clear controls for whether a recipe or list is personal or shared.
- Resolve simultaneous edits without silently overwriting another member's changes.

Personal health or dietary profile settings should not automatically become visible to every household member. Users should control what profile information is shared.

## 7. Key user journeys

### Journey A — Create the first weekly plan

1. User installs the app and creates an account or chooses a supported guest mode.
2. User selects country, currency, household size, diet, allergies, appliances, and optional nutrition targets.
3. User selects nearby or preferred supermarkets.
4. User enters a weekly budget and chooses which meals to plan.
5. User taps **Generate weekly plan**.
6. The app displays a seven-day plan, estimated basket cost, daily nutrition, and any constraint warnings.
7. User locks preferred meals and replaces any meals they do not want.
8. User confirms the plan and opens the consolidated shopping list.

### Journey B — Import and save a recipe

1. User shares a recipe link to PantryWeek or pastes a URL in the app.
2. The app extracts available recipe details.
3. User reviews the import preview and corrects uncertain fields.
4. User selects a cookbook collection and saves the recipe.
5. The recipe becomes available to search and use in future meal plans.

### Journey C — Prepare meals in batches

1. User opens a weekly plan and enables Meal Prep Mode.
2. User selects the days and recipes to prepare in advance.
3. The app calculates batch quantities and groups shared preparation tasks.
4. User reviews the preparation schedule and food-storage guidance.
5. User completes tasks and marks portions as stored or consumed.

### Journey D — Shop with another household member

1. User creates a household and shares an invite code.
2. Another member joins.
3. User shares the weekly plan and shopping list.
4. Either member checks off items while shopping.
5. Changes synchronize for both members.

## 8. Suggested screen inventory

| Screen | Main purpose | Important elements |
|---|---|---|
| Onboarding | Collect initial setup | Country, household, diet, allergies, appliances, optional goals |
| Home | Weekly overview | Today's meals, weekly budget, nutrition snapshot, shopping shortcut |
| Weekly Plan | View and edit meals | Seven-day layout, meal cards, generate, lock, replace |
| Plan Setup | Configure generation | Dates, budget, stores, household, meal types, constraints |
| Plan Results | Review generated plan | Meals, nutrition, basket estimate, warnings, substitutions |
| Recipe Search | Find saved recipes | Search, filters, collections, favorites |
| Recipe Details | View a recipe | Ingredients, instructions, servings, nutrition, source, add to plan |
| Import Recipe | Add from link or share | URL, shared content, extraction status, editable preview |
| Scan Recipe | Photograph a recipe | Camera, crop, OCR preview, correction workflow |
| Cookbooks | Organize recipes | Collections, tags, favorites |
| Shopping List | Shop for ingredients | Consolidated items, checkboxes, aisle/store grouping, cost |
| Meal Prep | Organize batch cooking | Session schedule, batch quantities, task checklist, storage notes |
| Store Selection | Choose supermarkets | Search, nearby branches, map/list, preferred-store order |
| Nutrition Dashboard | Review planned nutrition | Calories, protein, carbohydrates, fat by day and meal |
| Household | Collaborate | Members, invite code, shared plans and lists, roles |
| Settings | Manage preferences | Profile, units, privacy, notifications, account, integrations |

## 9. Core planning and optimization logic

The meal planner should be implemented as a constraint-based recommendation and optimization system, not as a text generator alone.

### 9.1 Hard constraints

A candidate plan must satisfy:

- Declared allergies and strict dietary exclusions.
- Available appliances and equipment, unless the user permits recipes requiring unavailable equipment.
- User-selected meal count and household serving requirements.
- Any locked meals or recipes.
- Any strict budget maximum, when the app has sufficiently reliable price information.

When no valid plan exists, the app should explain which constraints prevent generation and suggest user-controlled changes. It must never silently relax an allergy restriction.

### 9.2 Soft objectives

Among valid plans, optimize for:

- Staying close to the weekly budget.
- Meeting calorie and macro targets as closely as practical.
- User taste preferences and favorite recipes.
- Meal variety.
- Reasonable preparation time and cooking effort.
- Reuse of ingredients to reduce waste.
- Preference for selected stores and available products.
- Seasonal or promotional ingredients, when reliable data exists.

### 9.3 Cost calculation

For each candidate plan:

1. Expand each recipe to the required serving count.
2. Normalize ingredients and consolidate compatible quantities.
3. Subtract pantry quantities where the user has entered reliable amounts.
4. Match remaining ingredients to store products where possible.
5. Calculate package quantities and basket cost when package sizes and prices are known.
6. Report unmatched items and uncertain prices separately.
7. Compare the estimated basket cost with the weekly budget.

When prices are available from more than one selected store, the planner may compare a single-store basket with a multi-store basket. It should account for the inconvenience of visiting multiple stores and let the user choose whether minimizing cost or minimizing store visits matters more.

### 9.4 Nutrition calculation

Nutrition should be calculated from ingredient quantities and a nutrition reference source where possible. If a recipe already contains nutrition data, the app should retain the source and indicate whether the values were imported or recalculated. Nutrition values should be recalculated when servings or ingredient quantities change.

### 9.5 Ingredient identity and substitutions

Maintain a canonical ingredient catalogue with:

- Canonical name and aliases.
- Ingredient form and preparation state.
- Common units and validated conversions.
- Dietary and allergen metadata where available.
- Optional retailer product mappings.

Substitution recommendations must check allergies and dietary restrictions before evaluating price or taste similarity.

## 10. Data model — initial proposal

The following entities provide a starting point for implementation. The final schema may be normalized differently in the database.

| Entity | Important fields | Purpose |
|---|---|---|
| User | id, email/auth provider, country, currency, unit preference | Account and market settings |
| UserProfile | user_id, household size, diet, allergies, dislikes, appliances, cooking preferences | Personal planning constraints |
| NutritionTarget | user_id, calories, protein, carbohydrates, fat, effective dates | Daily goals |
| Household | id, name, owner_id, invite-code metadata | Shared household container |
| HouseholdMember | household_id, user_id, role, joined_at | Membership and permissions |
| Store | id, retailer, country, branch, address, coordinates | Retailer and branch catalogue |
| UserStore | user_id, store_id, priority, selected | User's preferred stores |
| Recipe | id, owner_id, title, description, servings, times, instructions, source URL | Recipe record |
| RecipeIngredient | recipe_id, ingredient_id, original text, quantity, unit, notes | Recipe ingredient lines |
| Ingredient | id, canonical name, aliases, form, conversion metadata | Ingredient normalization |
| RecipeCollection | id, owner_id, name, visibility | Personal cookbooks |
| RecipeCollectionItem | collection_id, recipe_id | Recipe-to-collection mapping |
| MealPlan | id, owner/household id, start date, duration, budget, status | Weekly plan |
| PlannedMeal | plan_id, date, meal type, recipe_id, servings, locked | Scheduled recipe |
| GroceryList | id, plan_id, household_id, status | Shopping list |
| GroceryItem | list_id, ingredient_id, quantity, unit, checked, pantry status, store_id | Consolidated shopping item |
| Product | id, store_id, name, barcode, package size, price, currency, updated_at | Retail product data |
| RecipeNutrition | recipe_id, per-serving values, source, confidence | Nutrition estimates |
| MealPrepTask | plan_id, task, scheduled time, status, related recipes | Batch-preparation workflow |
| ImportJob | user_id, source, input, status, extracted data, errors | Recipe import tracking |

For shared data, include ownership and access-control fields. Do not assume that every recipe or profile is household-visible.

## 11. Android implementation considerations

These are implementation suggestions rather than mandatory technology decisions.

### Android client

- Kotlin as the primary language.
- Jetpack Compose for the user interface.
- Material 3 components and responsive layouts.
- ViewModel-based screen state and a unidirectional data-flow approach.
- Room for local persistence and offline access to plans, recipes, and shopping lists.
- WorkManager for background synchronization and deferred import or image-processing work.
- Android CameraX for recipe scanning and image capture.
- Android Sharesheet and intent handling for receiving recipe links from other apps.
- Runtime permissions for camera and optional location access.

### Backend services

A backend is recommended for account synchronization, household sharing, retailer data, recipe imports, and cross-device access.

Potential service boundaries:

- Authentication and user profiles.
- Recipe and cookbook storage.
- Meal-plan generation and optimization.
- Ingredient normalization and nutrition calculation.
- Retailer, product, and price integrations.
- Household collaboration and synchronization.
- Recipe import and OCR processing, if not performed on-device.
- Notifications and scheduled reminders.

The backend technology and hosting provider are open decisions. Keep retailer and recipe-source integrations behind adapters so that one provider can be added or replaced without redesigning the planner.

### Offline behavior

The app should allow users to view saved recipes, open the current plan, and use an already generated shopping list while offline. Edits should be saved locally and synchronized when connectivity returns. Conflicting changes to shared lists need an explicit merge strategy.

## 12. Privacy, security, and permissions

- Request location only for nearby-store discovery; provide manual store search as an alternative.
- Request camera access only for recipe scanning.
- Explain whether recipe images or extracted content are processed on-device or sent to a server.
- Use secure authentication and encrypted network communication.
- Protect household invite codes and validate membership on the backend.
- Apply least-privilege access to personal recipes, household content, and profile data.
- Provide account and data deletion controls.
- Do not expose a member's allergies, nutrition targets, or other personal profile details to the household by default.
- Clearly disclose any third-party retailer, delivery, analytics, or OCR service involved.

## 13. Notifications and reminders

Notifications should be optional and configurable. Useful examples include:

- Weekly reminder to generate or review a meal plan.
- Shopping reminder before a planned shopping day.
- Meal-prep reminder for a scheduled batch-cooking session.
- Reminder that a shared shopping list has changed.
- Reminder to review a recipe import that needs corrections.

Do not send marketing or promotional notifications by default.

## 14. MVP scope and development phases

A staged release reduces the risk of making retailer integrations and advanced automation prerequisites for the core experience.

### MVP — core planning and shopping list

- Android onboarding and editable user profile.
- Diet, allergy, preference, appliance, household-size, and nutrition-target settings.
- Manual supermarket selection and saved preferred stores.
- Seven-day meal-plan generation from an initial curated or imported recipe library.
- Weekly budget input and cost estimates using available/manual price data.
- Recipe details and basic personal cookbook collections.
- Consolidated grocery list with duplicate ingredient handling.
- Pantry-item exclusion and manual shopping-list editing.
- Local persistence and basic offline access.

**MVP success condition:** A user can configure their restrictions and budget, generate a week of meals, review the plan, and obtain a consolidated shopping list that is practical to use in a supermarket.

### Phase 2 — importing and meal-prep workflows

- Recipe URL import and Android Share-menu integration.
- Recipe scanning and OCR review.
- More complete nutrition calculation and macro dashboard.
- Meal Prep Mode with batch quantities and task scheduling.
- More advanced ingredient normalization and substitution support.

### Phase 3 — store intelligence and household collaboration

- Nearby-store discovery and branch selection.
- Retailer product catalogues and price integrations where available.
- Multi-store basket comparison and improved package-size calculations.
- Household invite codes, shared plans, and synchronized shopping lists.
- Shared cookbook collections.

### Phase 4 — online ordering and advanced optimization

- US online grocery ordering through supported retailer or delivery partners.
- Product matching, substitution review, and basket handoff.
- Advanced budget optimization and store-visit minimization.
- More personalized recommendations based on explicit user feedback.

## 15. Initial acceptance criteria

The following are testable product-level acceptance criteria for the first release.

1. A user can set a household size, select a diet, enter allergies, choose appliances, and save the profile.
2. A user can enter a weekly budget and select at least one preferred supermarket.
3. The planner does not include a recipe containing a declared allergen when that information is present in the recipe data.
4. The planner can generate a seven-day plan with the selected meal types and serving counts from the available recipe library.
5. A user can lock one meal and regenerate another meal without losing the locked meal.
6. The plan displays calories and macros when sufficient nutrition data exists and labels missing or estimated values.
7. The shopping list combines compatible duplicate ingredients from different recipes and retains incompatible forms as separate entries.
8. Changing a recipe's serving count updates its ingredient quantities and the consolidated list.
9. A user can mark pantry items so they are not included in the remaining shopping basket.
10. A user can manually add, edit, remove, and check off grocery items.
11. A user can save a recipe to a named personal collection.
12. Meal Prep Mode can calculate batch quantities and provide a checklist for the selected recipes.
13. The current plan and shopping list remain viewable without an active network connection after they have been saved.
14. The interface clearly labels uncertain prices, nutrition estimates, and incomplete recipe imports.
15. A user can use the app's core planning and shopping-list functions without granting location or camera permission.

## 16. Key risks and dependencies

| Risk or dependency | Why it matters | Product response |
|---|---|---|
| Retailer price and inventory access | Many stores do not expose complete public APIs; data may vary by branch | Start with manual/estimated prices and integrate providers through adapters |
| Product matching | A recipe ingredient may map to several package sizes or brands | Show product matches for user review and preserve unmatched items |
| Recipe import restrictions | Sites and social platforms expose different amounts of content | Support URLs, Android sharing, user review, and manual entry; respect platform terms |
| Ingredient normalization | Similar names do not always mean interchangeable ingredients | Use canonical identities, forms, aliases, and conservative merge rules |
| Nutrition accuracy | Imported recipes and ingredient databases may be incomplete | Show sources, confidence, missing values, and editable estimates |
| Allergy safety | Incomplete ingredient or packaged-product data can create risk | Treat declared allergies as hard constraints and show explicit uncertainty warnings |
| Meal-prep storage advice | Safe storage varies by food and conditions | Use reliable, market-appropriate guidance; do not assume all meals last five days |
| Household synchronization | Multiple people may edit the same list at once | Use versioning or item-level synchronization and visible conflict handling |
| Market differences | Retailers, currencies, units, and delivery services vary by country | Use country-specific configuration and integration adapters |

## 17. Decisions to make before implementation

The following points should be finalized during product design:

1. **Launch market:** Is the first release intended primarily for Japan, the United States, or both? This affects retailer integrations, food databases, currencies, units, and food-safety guidance.
2. **Account requirement:** Should users be able to use the MVP without creating an account, with cloud sync available after registration?
3. **Recipe data source:** Which nutrition and ingredient database should be used initially, and what are its licensing and market-coverage constraints?
4. **Retailer data:** Should the first version use manual prices, retailer integrations, or a combination?
5. **Meal planning approach:** Should the first version use a curated recipe catalogue, user-imported recipes, or both?
6. **Household model:** Should all members share one plan and list, or should the household support separate personal plans plus shared lists?
7. **Monetization:** Free, subscription, retailer referral/affiliate, or a combination? Any paid features should be clearly separated from essential allergy and safety functions.
8. **Cloud processing:** Should recipe OCR and import processing happen on-device, in the cloud, or through a hybrid approach?

## 18. Definition of success

The app is successful when users can repeatedly complete this cycle with little manual work:

**Set preferences → choose stores and budget → generate a realistic weekly plan → review nutrition and cost → get one consolidated shopping list → prepare meals → reuse the plan and recipes next week.**

The most important initial quality measures are:

- Percentage of generated plans accepted with few or no manual replacements.
- Percentage of shopping-list ingredients correctly consolidated.
- Difference between estimated and actual basket cost where actual prices are available.
- Number of users who complete a full plan-to-shopping-list cycle.
- Weekly plan reuse and retention.
- Recipe import success rate and correction rate.
- User-reported trust in allergy filtering and price transparency.

---

**End of specification.**
