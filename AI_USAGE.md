# AI Use 

During the development of our BiteBox Food Delivery System, our team used AI tools as supporting assistants. We used AI to better understand technical requirements, get coding suggestions, troubleshoot errors, improve documentation, and support testing.

The main AI tools used by our team were ChatGPT and Claude. AI was used to support our work, while the final implementation, decisions, and verification were handled by team members.

##  AI Tools Used

### ChatGPT

ChatGPT was used to:
- Explain programming concepts and project requirements.
- Provide guidance on Django backend and REST API implementation.
- Help identify and troubleshoot programming errors.
- Suggest test cases and explain testing results.
- Assist with documentation and technical explanations.

### Claude

Claude was also used by team members as an additional AI assistant for:
- Coding assistance and implementation ideas.
- Reviewing code and suggesting possible improvements.
- Troubleshooting technical problems.
- Understanding project structure and requirements.
- Supporting documentation and development tasks.

Both tools were used as assistants. Their suggestions were not automatically accepted without review.

## 3. My AI Usage — Aksunkar Serekbol

My main responsibilities in the project were API development, testing, and AI-related work.

I used ChatGPT to support several parts of my work:

### Backend and API Development

- Understanding Django models, views, URLs, and API logic.
- Working with order creation, order status transitions, and JWT authentication.
- Understanding courier assignment and delivery-related functionality.
- Working with payment and promo-code logic.
- Understanding how different backend components interact.

### Food Review Feature

- Getting explanations about model relationships and review functionality.
- Discussing implementation approaches for submitting and updating food reviews.
- Understanding how ratings can be displayed and calculated.
- Reviewing possible test cases for the review feature.

### Testing and Debugging

- Understanding Django test errors and debugging problems.
- Discussing test scenarios and expected results.
- Troubleshooting PostgreSQL, migration, and configuration issues.
- Understanding how to run and interpret automated tests.

### Documentation

- Using AI assistance to organize the project documentation.
- Preparing the use-case diagram with the main actors and system functions.
- Improving explanations and descriptions in technical documentation.

## 4. Human Verification and Responsibility

AI-generated suggestions were treated as guidance rather than final solutions.

Before applying suggestions, I reviewed whether they matched the existing project structure and requirements. I also made changes when the suggested approach did not fit the actual implementation.

I used the following commands to check and test the backend:

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test core
```

The core test suite was executed successfully with 26 tests passing.

I also reviewed the code changes and checked the results instead of relying only on AI-generated explanations.

## 5. What I Learned

Using AI tools helped me understand unfamiliar parts of Django and backend development more efficiently.

I learned how to:
- Investigate errors step by step.
- Understand the relationship between models, views, and API endpoints.
- Think about different test scenarios before accepting an implementation.
- Review AI-generated code instead of blindly copying it.
- Verify solutions through actual commands and automated tests.

The most important lesson was that AI can help during software development, but developers are still responsible for understanding, checking, and maintaining their code.

## 6. AI Usage by Other Team Members

Each team member should complete their own section with accurate information about their AI usage.

### Sofiya Safarova

- AI tools used: Claude Code (Claude, in the terminal and the desktop app).
- Tasks supported by AI:
  - Courier role: the courier pages, the delivery rules in `core/delivery.py` and the tests in `staff/test_courier.py`.
  - Merging my courier branch with Aksunkar's courier API. Both branches had a migration called core 0005, so AI suggested keeping hers and adding `picked_up_at` in a new migration 0007 with `ADD COLUMN IF NOT EXISTS`.
  - Admin panel (search, filters, menus inside the restaurant page, promo codes) and its tests in `staff/test_admin.py`.
  - The top of the README, the architecture diagram, and first drafts of my parts of the reports.
- How AI suggestions were checked:
  - I ran all tests on the local Docker database after every change and only then pushed. Migrations were tried on a clean local database before Darya ran them on the shared Supabase database.
  - Tests caught AI mistakes more than once. After the staff login redirect was changed, two old login tests failed and the redirect had to be done differently. `makemessages` rewrote about 1400 lines of the Russian translation file, so that change was thrown away and only the new strings were added.
  - I went through every flow in the browser with the demo accounts: a manager assigns a courier, the courier marks "Picked up" and "Delivered", the admin opens every list in `/admin/`.
  - I read every diff before committing and pushed myself. The rules in `core/delivery.py` were compared with our order statuses: a courier cannot pick up an order the kitchen has not started, or a cancelled one.
  - In the reports I checked every commit link and rewrote the parts about my own work in my own words.

### Darya Beloussova

- AI tools used: To be confirmed by the team member.
- Tasks supported by AI: To be completed.
- How AI suggestions were checked: To be completed.

### Dilnaz Tubekbayeva

- AI tools used: OpenAI Codex.
- Tasks supported by AI: Assistance with BiteBox customer interface development, including navigation, restaurant menus, favourites, cart, checkout, profile, localisation, budget meal selection, promo codes, and order management. Also used for debugging and Git integration.
- How AI suggestions were checked: I manually reviewed the code, checked its functionality, and made changes according to my own design decisions, including layouts, spacing, colours, buttons, and wording. I tested the implemented features in the browser. Automated testing resulted in 172 passing tests on PostgreSQL. The team's Promo model and courier functionality were preserved during integration.

### Sayazhan Zekenova

- **AI tools used:** Claude.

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

