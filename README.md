# LankaID: Identity Issuance Service

LankaID is a web portal for applying for, reviewing and issuing Sri Lankan **National Identity Cards (NIC)** and **passports**. Citizens apply online, upload documents, pay fees and book biometric appointments. Officers review applications in role-based queues, and directors export approved records for printing.

It was built as an academic prototype for **SE2030 – Software Engineering** (Year 2, Semester 1) at the **Faculty of Computing, SLIIT**.

> **Prototype notice:** card payments, biometric capture and document printing are simulated. Do not use real card details or personal data.

![Java](https://img.shields.io/badge/Java-17-ED8B00?logo=openjdk&logoColor=white)
![Spring Boot](https://img.shields.io/badge/Spring%20Boot-4.1.0-6DB33F?logo=springboot&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL%20Server-2019+-CC292B?logo=microsoftsqlserver&logoColor=white)
![Maven](https://img.shields.io/badge/Build-Maven-C71A36?logo=apachemaven&logoColor=white)

---

## Contents

- [Features](#features)
- [How an application flows](#how-an-application-flows)
- [Tech stack](#tech-stack)
- [Project structure](#project-structure)
- [Getting started](#getting-started)
- [Configuration](#configuration)
- [Using the system](#using-the-system)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)
- [Limitations](#limitations)
- [Team](#team)

---

## Features

### Citizens
- **Registration:** create an account and verify both the email address (6-digit code) and the phone number (SMS OTP).
- **Link existing documents:** match an existing NIC or passport against the government identity record.
- **Applications:** new NIC and passport applications, with drafts, document uploads (PDF/images, up to 10 MB) and resubmission after an officer asks for corrections.
- **Renewal and replacement:** renew or replace a lost NIC or passport, including the police report details for lost documents.
- **Payments:** pay application and booking-change fees through a simulated card gateway with card-number validation and receipts.
- **Biometric appointments:** choose a service centre, date and time slot, then download a QR appointment pass. Bookings can be changed up to 72 hours before the appointment.
- **Tracking and delivery:** follow each application's status, choose home delivery or collection, and confirm receipt.
- **Support:** in-app notifications, support requests answered by a CSR, and the "Ask LankaID" assistant.

### Walk-in visitors (no account needed)
- Book a walk-in appointment after verifying a phone number by SMS OTP.
- Pay the walk-in fee, download a QR pass, and recover a lost booking later.

### Officers
| Role | What they do |
| :--- | :--- |
| **NIC officer / Passport officer** | Work through the verification queue. They inspect applicant details and documents, then approve, reject, request specific corrections or refer the case to a director. They also run biometric check-ins by scanning the QR pass with a webcam or typing in the reference. |
| **Customer Service Representative (CSR)** | Manages walk-in schedules and check-ins, answers citizen support requests and hands over finished documents. |
| **Director** | Answers officer referrals with a recommendation and exports biometric-complete applications as CSV print batches. |
| **System administrator** | Creates and manages officer accounts, service centres, application fees, public announcements and maintenance mode. |

---

## How an application flows

```mermaid
flowchart LR
    A[Citizen registers<br/>email + SMS OTP] --> B[Draft and submit<br/>application + documents]
    B --> C{Officer review}
    C -- Correction needed --> B
    C -- Rejected --> X[Closed]
    C -- Unclear case --> D[Director referral] --> C
    C -- Approved --> E[Pay fee]
    E --> F[Book biometric slot<br/>QR pass]
    F --> G[Check-in and<br/>biometric capture]
    G --> H[Director print export]
    H --> I[Delivery or<br/>collection handover]
```

---

## Tech stack

| Layer | Technology |
| :--- | :--- |
| Language | Java 17 |
| Framework | Spring Boot 4.1 (Web MVC, Data JPA, Validation, Mail) |
| Views | Server-side rendered Thymeleaf templates |
| Styling | Tailwind CSS (CDN) and a shared theme in `static/css/government-theme.css` |
| Database | Microsoft SQL Server 2019+ (24 tables, schema validated by Hibernate) |
| Security | BCrypt password and OTP hashing (`spring-security-crypto`), session-based login |
| QR codes | ZXing (generation) and jsQR (webcam scanning in the browser) |
| Messaging | Gmail SMTP for email codes, an HTTP SMS gateway for phone OTP |
| Assistant | A rule-based citizen guide, with an optional LLM backend that is off by default |
| Build | Maven (wrapper included), Lombok |

---

## Project structure

The code is organised by business module. Each module has its own `Controller`, `Service`, `Model`, `Repository` and `Dto` packages.

```
identity-issuance-service/
├── database/                         SQL Server schema and incremental scripts
│   ├── current-database-schema.sql   full schema for a fresh database
│   └── *.sql                         incremental updates and data reset
├── src/main/java/lk/sliit/identityissuanceservice/
│   ├── User_Mgmt/                                    registration, login, password reset
│   ├── Citizen_Application_Mgmt/                     new NIC and passport applications
│   ├── Document_Renewal_Replacement_And_Delivery_Mgmt/  renewals, replacements, delivery
│   ├── Verification_And_Approval_Management/         officer queues and decisions
│   ├── Biometric_And_Appointment_Mgmt/               slots, bookings, QR passes, check-in
│   ├── Citizen_Support_And_Service_Mgmt/             walk-ins and support requests
│   ├── Payment_Mgmt/                                 simulated card payments
│   ├── OTP_Mgmt/                                     email and SMS one-time codes
│   ├── Notification_Mgmt/                            in-app notifications (Observer pattern)
│   ├── Admin_Mgmt/                                   admin tools, print export, maintenance mode
│   └── Chatbot_Mgmt/                                 "Ask LankaID" assistant
├── src/main/resources/
│   ├── application.properties
│   ├── Chatbot/citizen-guide.json    knowledge base for the assistant
│   ├── templates/                    Thymeleaf pages (citizen_frontends/, officers_frontends/, fragments/)
│   └── static/                       CSS, JavaScript and images
├── src/test/java/                    unit and integration tests
└── uploads/                          uploaded documents (created at runtime, git-ignored)
```

---

## Getting started

### Prerequisites
- **JDK 17** or later
- **Microsoft SQL Server 2019+**, plus SQL Server Management Studio or Azure Data Studio
- **Git**
- Optional, but needed for registration: a Gmail account with an **App Password**, and access to an SMS gateway

Maven doesn't need to be installed because the project includes the Maven wrapper (`mvnw` / `mvnw.cmd`).

### 1. Clone the project
```bash
git clone <repository-url>
cd identity-issuance-service
```

### 2. Create the database
Open `database/current-database-schema.sql` in SSMS or Azure Data Studio and run the whole file.

- It creates the `identity_issuance_service` database if it doesn't exist, then creates every table.
- For safety, it stops if the database already contains application tables. Run it against a fresh database.
- If you're upgrading an older copy of the database, apply the matching incremental scripts in `database/` instead.

The app runs with `spring.jpa.hibernate.ddl-auto=validate`, so Hibernate **won't create or change tables**. It refuses to start if the schema doesn't match the entities.

### 3. Check the database connection
The default connection in `src/main/resources/application.properties` uses Windows authentication on `localhost:1433`:

```properties
spring.datasource.url=jdbc:sqlserver://localhost:1433;databaseName=identity_issuance_service;integratedSecurity=true;encrypt=true;trustServerCertificate=true;sendTimeAsDatetime=false;
```

To use a SQL Server login instead (for example on macOS or Linux), override the connection with environment variables:

```bash
SPRING_DATASOURCE_URL="jdbc:sqlserver://localhost:1433;databaseName=identity_issuance_service;encrypt=true;trustServerCertificate=true;sendTimeAsDatetime=false;"
SPRING_DATASOURCE_USERNAME=sa
SPRING_DATASOURCE_PASSWORD=<your-password>
```

### 4. Set the email and SMS credentials
Citizen registration and walk-in booking need working email and SMS delivery. See [Configuration](#configuration).

### 5. Run the application
```powershell
# Windows
.\mvnw.cmd spring-boot:run
```
```bash
# macOS / Linux
./mvnw spring-boot:run
```

Open **http://localhost:8080**.

---

## Configuration

Secrets are read from environment variables. Don't commit them to `application.properties`.

| Variable | Purpose | Needed for |
| :--- | :--- | :--- |
| `LANKAID_MAIL_USERNAME` | Gmail address that sends verification codes | Email OTP |
| `LANKAID_MAIL_APP_PASSWORD` | Google App Password for that account | Email OTP |
| `LANKAID_MAIL_FROM` | Sender address shown to users (defaults to the username) | Optional |
| `APP_SMS_URL` | Full URL of the SMS gateway endpoint (overrides `app.sms.url`) | SMS OTP |
| `LANKAID_SMS_API_KEY` | Bearer token for the SMS gateway | SMS OTP |
| `LANKAID_CHATBOT_LLM_ENABLED` | `true` to let the assistant use an LLM | Optional (default `false`) |
| `LANKAID_CHATBOT_API_URL` | Chat-completions endpoint for the LLM | Optional |
| `LANKAID_CHATBOT_API_KEY` | API key for the LLM | Optional |
| `LANKAID_CHATBOT_MODEL` | Model name for the LLM | Optional |

**PowerShell example:**
```powershell
$env:LANKAID_MAIL_USERNAME="your-email@gmail.com"
$env:LANKAID_MAIL_APP_PASSWORD="your-app-password"
$env:APP_SMS_URL="http://<gateway-host>:8080/sms"
$env:LANKAID_SMS_API_KEY="your-sms-api-key"
```

Other settings in `application.properties`:

| Property | Default | Meaning |
| :--- | :--- | :--- |
| `server.port` | `8080` | HTTP port |
| `app.upload.directory` | `uploads` | Where uploaded documents are stored |
| `spring.servlet.multipart.max-file-size` | `10MB` | Largest single upload |
| `app.otp.ttl-seconds` | `180` | How long an SMS code stays valid |
| `app.otp.max-attempts` | `5` | Wrong guesses allowed per code |
| `app.otp.resend-seconds` | `60` | Wait before a code can be resent |
| `app.registration.email-code-minutes` | `10` | How long an email code stays valid |
| `app.chatbot.requests-per-minute` | `30` | Rate limit for the assistant |

---

## Using the system

### Default administrator
When the application starts, it creates (or resets) the system administrator account:

| Email | Password |
| :--- | :--- |
| `admin@gov.lk` | `admin12345` |

Sign in at `/login` on the officer tab. Then create officer accounts (NIC officer, passport officer, CSR, director) from the admin dashboard.

> These credentials are hard-coded in `AdminAccountService` for demonstration. Change them before running the app anywhere other than your own machine.

### Main pages
| Page | URL |
| :--- | :--- |
| Landing page | `/` |
| Sign in (citizen and officer) | `/login` |
| Citizen registration | `/register` |
| Citizen dashboard | `/citizen/dashboard` |
| Walk-in booking (no account) | `/walk-in` |
| Recover a walk-in booking | `/walk-in/recover` |
| Admin dashboard | `/officer/admin` |
| NIC / passport officer queue | `/officer/nic`, `/officer/passport` |
| CSR dashboard | `/officer/csr` |
| Director dashboard | `/officer/director` |

### Demo walkthrough
1. **Citizen:** register, verify the email and phone, sign in and submit a new NIC application with its documents.
2. **NIC officer:** open the queue, review the application, then approve it or request a correction.
3. **Citizen:** pay the fee, book a biometric slot and download the QR pass.
4. **NIC officer:** scan the pass (or enter its reference) and complete the simulated biometric capture.
5. **Director:** export the print batch as CSV.
6. **CSR / citizen:** complete the collection handover or confirm delivery.

To clear citizen data between demos, run `database/reset-citizen-data.sql`.

---

## Testing

```powershell
.\mvnw.cmd test        # Windows
./mvnw test            # macOS / Linux
```

The `src/test/java` folder contains unit tests and Spring Boot integration tests. They cover registration and OTP, the application workflow, verification decisions, payments, booking changes, walk-ins, support requests, admin tools, the print export, maintenance mode and the assistant.

The `@SpringBootTest` integration tests start the full application, so they need the **SQL Server database to be running and reachable**, just like the app itself.

---

## Troubleshooting

| Problem | Likely cause and fix |
| :--- | :--- |
| `Schema-validation: missing table [...]` on startup | The schema script wasn't run, or the database is outdated. Run `current-database-schema.sql` on a fresh database, or apply the incremental scripts. |
| `This driver is not configured for integrated authentication` | Windows authentication isn't available to the JDBC driver. Use a SQL Server login through the `SPRING_DATASOURCE_*` variables shown above. |
| `Login failed for user` | Check the SQL Server login, and make sure TCP/IP is enabled on port 1433 in SQL Server Configuration Manager. |
| Email codes never arrive | Set `LANKAID_MAIL_USERNAME` and `LANKAID_MAIL_APP_PASSWORD`. Gmail needs an App Password, not the normal account password. |
| SMS codes never arrive | Make sure the gateway in `APP_SMS_URL` is reachable from your machine and `LANKAID_SMS_API_KEY` is set. |
| Pages look unstyled | The pages load Tailwind and Google Fonts from CDNs, so the browser needs internet access. |
| Port 8080 already in use | Stop the other process, or start with `--server.port=8081`. |

---

## Limitations

- **Simulated services:** the payment gateway, biometric capture and card printing are all simulated.
- **Local file storage:** uploaded documents are saved on the server's disk (`uploads/`), not in encrypted storage.
- **No migration tool:** schema changes are applied by hand with SQL scripts.
- **Demo admin credentials:** the default administrator account is hard-coded.
- **CDN dependency:** styling relies on the Tailwind Play CDN, which Tailwind doesn't recommend for production.

### Possible next steps
- Add Flyway migrations and a containerised SQL Server for one-command setup.
- Compile Tailwind at build time instead of loading it from the CDN.
- Move the admin credentials and the database connection fully into environment variables.
- Store documents in encrypted object storage with expiring download links.
- Connect a real payment gateway and real biometric devices.

---

## Team

| Member | Student ID | Module |
| :--- | :--- | :--- |
| **Marikcar A A A** | IT25101235 | User management; verification and approval (plus OTP, payments and integration tests) |
| **Jeniviya** | IT25100689 | Citizen application management |
| **Weerakoon W M Y B** | IT25100565 | Biometric and appointment management (plus admin officer management and the portal theme) |
| **Rithika** | IT25100885 | Document renewal, replacement and delivery |
| **Dharshan S** | IT25100604 | Citizen support and service management (walk-ins, support requests, handover) |

---

## Acknowledgements

Developed for **SE2030 – Software Engineering**, Faculty of Computing, **Sri Lanka Institute of Information Technology (SLIIT)**.

This is an academic project and is not affiliated with the Department for Registration of Persons, the Department of Immigration and Emigration, or the Government of Sri Lanka.