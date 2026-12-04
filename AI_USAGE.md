# AI Use

## 1. Overview

During the development of our BiteBox Food Delivery System, our team used AI tools as supporting assistants. We used them to understand technical requirements, explore implementation approaches, troubleshoot errors, plan and interpret tests, and improve project documentation.

The AI tools reported by team members include ChatGPT, Claude Code, and OpenAI Codex. AI assistance supported the development process, but it did not replace the team's work. Team members remained responsible for reviewing suggestions, making implementation decisions, testing the application, and maintaining the code.

## 2. AI Tools Used

### ChatGPT

Team members used ChatGPT to:
- Explain programming concepts and project requirements.
- Provide guidance on Django backend development and REST API implementation.
- Help investigate and troubleshoot programming, database, and configuration errors.
- Suggest test scenarios and explain testing results.
- Support technical documentation and explanations.

### Claude and Claude Code

Team members used Claude and Claude Code for:
- Coding assistance and implementation ideas.
- Understanding project structure and technical requirements.
- Reviewing code and considering possible improvements.
- Troubleshooting technical problems.
- Supporting development tasks and documentation.

### OpenAI Codex

OpenAI Codex was used to support customer-facing interface development, debugging, testing, and Git-related work.

AI-generated suggestions were treated as assistance, not as automatically correct solutions. Team members reviewed and adapted suggestions before using them.

## 3. Individual AI Usage

### 3.1 Aksunkar Serekbol

My main responsibilities in the project were API development, testing, and AI-related work.

I used ChatGPT to support several parts of my work:

#### Backend and API Development

- Understanding Django models, views, URLs, and API logic.
- Working with order creation, order status transitions, and JWT authentication.
- Understanding courier assignment and delivery-related functionality.
- Working with payment and promo-code logic.
- Understanding how different backend components interact.

#### Food Review Feature

- Getting explanations about model relationships and review functionality.
- Discussing implementation approaches for submitting and updating food reviews.
- Understanding how ratings can be displayed and calculated.
- Reviewing possible test cases for the review feature.

#### Testing and Debugging

- Understanding Django test errors and debugging problems.
- Discussing test scenarios and expected results.
- Troubleshooting PostgreSQL, migration, and configuration issues.
- Understanding how to run and interpret automated tests.

#### Documentation

- Using AI assistance to organize the project documentation.
- Preparing the use-case diagram with the main actors and system functions.
- Improving explanations and descriptions in technical documentation.

#### Human Verification

AI-generated suggestions were treated as guidance rather than final solutions. Before applying suggestions, I reviewed whether they matched the existing project structure and requirements. I also made changes when the suggested approach did not fit the actual implementation.

I used the following commands to check and test the backend:

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test core
```

The core test suite was executed successfully with 26 tests passing. I also reviewed the code changes and checked the results instead of relying only on AI-generated explanations.

#### What I Learned

Using AI tools helped me understand unfamiliar parts of Django and backend development more efficiently. I learned how to investigate errors step by step, understand the relationship between models, views, and API endpoints, consider test scenarios before accepting an implementation, review AI-generated code, and verify solutions through actual commands and automated tests.

The most important lesson was that AI can help during software development, but developers are still responsible for understanding, checking, and maintaining their code.

### 3.2 Sofiya Safarova

- **AI tools used:** Claude Code (Claude, in the terminal and the desktop app).

- **Tasks supported by AI:**
  - Courier role: the courier pages, the delivery rules in `core/delivery.py` and the tests in `staff/test_courier.py`.
  - Merging my courier branch with Aksunkar's courier API. Both branches had a migration called core 0005, so AI suggested keeping hers and adding `picked_up_at` in a new migration 0007 with `ADD COLUMN IF NOT EXISTS`.
  - Admin panel (search, filters, menus inside the restaurant page, promo codes) and its tests in `staff/test_admin.py`.
  - The top of the README, the architecture diagram, and first drafts of my parts of the reports.

- **How AI suggestions were checked:**
  - I ran all tests on the local Docker database after every change and only then pushed. Migrations were tried on a clean local database before Darya ran them on the shared Supabase database.
  - Tests caught AI mistakes more than once. After the staff login redirect was changed, two old login tests failed and the redirect had to be done differently. `makemessages` rewrote about 1400 lines of the Russian translation file, so that change was thrown away and only the new strings were added.
  - I went through every flow in the browser with the demo accounts: a manager assigns a courier, the courier marks "Picked up" and "Delivered", the admin opens every list in `/admin/`.
  - I read every diff before committing and pushed myself. The rules in `core/delivery.py` were compared with our order statuses: a courier cannot pick up an order the kitchen has not started, or a cancelled one.
  - In the reports I checked every commit link and rewrote the parts about my own work in my own words.

### 3.3 Darya Beloussova

- **AI tools used:** ChatGPT

- **Tasks supported by AI:**

  **SQL query and database planning**
  - Suggestions for structuring the order/customer query and explaining how query output can inform business decisions.

  **Database roles and security planning**
  - Guidance on PostgreSQL role groups and protecting database credentials.

  **Supabase setup and query-performance testing**
  - Troubleshooting ideas for database connectivity and an approach to compare indexed and non-indexed queries at different row counts.

- **How AI suggestions were checked:**
  - Reviewed the query against the actual table relationships and selected fields; verified its output in the database.
  - Checked the role-creation script and used NOLOGIN roles; kept .env out of the public repository.
  - Identified the IPv6 connection issue and switched to the Session Pooler; ran tests in my test database and recorded the results.

### 3.4 Dilnaz Tubekbayeva

- **AI tools used:** OpenAI Codex.

- **Tasks supported by AI:**
  - Customer pages: navigation, menus, favourites, cart, checkout and profile.
  - Budget meal selection, localisation, promo integration, order tracking, cancellation and repeat orders.
  - Saved card and address selection, debugging, tests and Git integration.

- **How AI suggestions were checked:**
  - I manually checked customer pages and ordering flows in the browser and adjusted layouts, spacing, colours, buttons and wording according to my design decisions.
  - I noticed missing salads and sides in the budget picker. The category mapping was corrected and a regression test was added.
  - Automated checks covered prices, availability, discounts and access permissions. All 172 tests passed on PostgreSQL.
  - Integration preserved the team's Promo model and courier functionality and aligned payment rules across the API and staff pages.

### 3.5 Sayazhan Zekenova

- **AI tools used:** ChatGPT.

- **Tasks supported by AI:**
  - Understanding and developing the custom user model, user registration, and JWT-based authentication API.
  - Working with restaurants, categories, dishes, and the restaurant/dish search API.
  - Understanding role-based access and the employee and courier roles added to the user model.
  - Working through Django model and migration changes, including migration conflicts and restaurant opening-hours fields.
  - Troubleshooting Django and PostgreSQL setup problems and understanding Git commands for committing and pushing changes.
  - Preparing and improving project documentation, including the project aim and objectives.

- **How AI suggestions were checked:**
  - I reviewed suggested code and adapted it to the existing project structure rather than accepting it automatically.
  - I ran `python manage.py check` to check the Django project configuration.
  - I ran `python manage.py test accounts`; the accounts test suite completed with 9 tests passing.
  - I ran `python manage.py migrate` and `python manage.py showmigrations` to apply and verify database migrations.
  - I checked the application in the browser, including the restaurant search page, and captured a screenshot showing a search for “pizza” and the matching Casa Pizza result.
  - I reviewed Git changes and submitted my work through the team's GitHub pull request workflow.

## 4. Team Responsibility and Verification

Across the project, AI suggestions were checked against the actual codebase, project requirements, database structure, and application behaviour. Team members used different forms of verification, including:
- Running Django system checks and migration checks.
- Running automated tests against local or test databases.
- Checking database queries and migration behaviour.
- Testing customer, courier, manager, and admin workflows in the browser.
- Reviewing code diffs before committing and integrating changes.
- Checking documentation and commit links for accuracy.

The verification methods and test results listed in each individual section reflect the work reported by that team member. They should not be interpreted as one test run performed by every member.
