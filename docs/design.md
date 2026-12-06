# Design: Embeddable Widget & Lead-Capture Platform

## Problem
Customers create widgets and install them on any website with one script tag. Visitors submit the form. The backend validates the data, protects against abuse, adds location data, stores it, and shows it to the widget owner in a dashboard.

## Data model

**users** (the tenants)
- id (uuid, primary key)
- email (unique)
- password_hash
- created_at

**widgets**
- id (uuid, primary key)
- user_id (foreign key to users) - the tenant who owns it
- type (signup_form, contact_form or cta)
- title, description
- fields (JSON list of form fields)
- button_text
- options (JSON display options)
- version (integer, increases on every edit; used for cache busting)
- created_at, updated_at

**submissions**
- id (uuid, primary key)
- widget_id (foreign key to widgets)
- user_id (copied from the widget, so every query can filter by tenant)
- data (JSON: what the visitor submitted)
- ip
- country, city, geo_provider (all nullable: stay empty if geo lookup fails)
- idempotency_key (unique, nullable)
- created_at

**Indexes**
- widgets(user_id)
- submissions(widget_id, created_at)
- submissions(user_id, created_at)
- unique index on submissions(idempotency_key)

## Three request paths

**1. Owner (authenticated)**
- POST /auth/signup, POST /auth/login
- POST /widgets, GET /widgets, GET /widgets/{id}, PUT /widgets/{id}, DELETE /widgets/{id}
- GET /widgets/{id}/snippet (returns the script tag)
- GET /dashboard/submissions, GET /dashboard/stats

**2. Customer website (public, cached, CORS)**
- GET /widget.v1.js (versioned bundle, long cache)
- GET /widgets/{id}/config (small JSON, short cache)

**3. Visitor (public, CORS, protected)**
- POST /submissions

## Submission pipeline
1. Validate the payload (type, size, required fields) -> 400/413/422, never 500
2. Honeypot check -> silently drop if filled
3. Rate limit per IP and per widget -> 429
4. Geo enrichment: provider A, then provider B, then store without geo
5. Store the submission
6. Background job: send confirmation email/webhook (failure is logged and never affects the response)

## Layers
- routes: HTTP only (parse request, return response)
- services: business logic (validation rules, pipeline, enrichment)
- repositories: all SQL
- jobs: background email with retries

## Explicit non-goal
This project does not include real hosting, a domain, or a CDN, and it does not include a drag-and-drop form builder. The customer site is a plain HTML file on a second local port, and the widget UI stays minimal because the focus is the backend.