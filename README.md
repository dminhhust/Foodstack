# Restaurant AI System

Three independent services:

- `main-app/` — chat, recommendation, RAG, auth, history, internal reviews
- `restaurant-scraper/` — initial and bulk crawling from OpenStreetMap / Overpass
- `review-updater/` — daily aggregation of internal reviews into restaurant ranking fields

This version is billing-free for maps/data and uses Gemini only for chat generation. The assistant now calls the Gemini API with `gemma-3-27b-it` and rotates across your own server-side API keys from `GEMINI_API_KEYS`.


## Requirements

- **PostgreSQL** – Database server
- **Cloudflared** – Tunneling tool (download from [Cloudflare](https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/installation/))
- **Placeholders** – Fill in all placeholder values in `.env` files and Python configuration files before starting

## Setup Instructions

### 1. Install and Configure PostgreSQL

- Install PostgreSQL on your system (version 12 or later recommended).
- Create a database and a user with appropriate privileges.
- Note down the database name, user, password, and host (usually `localhost`).

### 2. Install and Configure Cloudflared

- Download `cloudflared` for your operating system from the official Cloudflare website.
- Verify installation by running `cloudflared --version` in your terminal.
- (Optional) Authenticate with your Cloudflare account: `cloudflared tunnel login`

### 3. Fill in Placeholders

- Locate all `.env` files in the project (e.g., backend `.env`, frontend `.env`) and any Python configuration files (e.g., `config.py`, `settings.py`).
- Replace placeholder values such as:
  - Database connection string: `postgresql://user:password@localhost/dbname`
  - API keys, secret keys, or any other required environment variables.
- Ensure no placeholder remains (e.g., `your_password_here`, `change_me`).

### 4. Configure Vite Allowed Hosts

After starting the tunnel (see below), you will receive a Cloudflare tunnel URL (e.g., `https://your-app.trycloudflare.com`).  
Add this URL to the `server.allowedHosts` array in your Vite configuration file:

- **File:** `vite.config.js` (or `vite.config.ts` – adjust accordingly)
- **Example:**
  ```js
  export default defineConfig({
    server: {
      allowedHosts: [
        'your-app.trycloudflare.com',
        // ... other hosts
      ]
    }
  })

## Future updates
- Improve UI/UX of chat feature
- Extend database
- Improve restaurant scraper
- Implement review-updater