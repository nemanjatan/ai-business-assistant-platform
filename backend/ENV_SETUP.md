# Backend Environment Variables Setup

## Required Environment Variables

Your backend `.env` file needs **4 environment variables**:

### 1. OPENAI_API_KEY
- **What it is:** Your OpenAI API key for GPT-4 and embeddings
- **Where to get it:** https://platform.openai.com/api-keys
- **Format:** `sk-...`

### 2. SUPABASE_URL
- **What it is:** Your Supabase project URL
- **Where to find it:** Supabase Dashboard → Settings → API → Project URL
- **Format:** `https://xxxxx.supabase.co`
- **From your JWT:** Looks like `https://ceutocoivbirkmuqbuw.supabase.co`

### 3. SUPABASE_KEY (Anon/Public Key)
- **What it is:** The anon/public API key for basic database operations
- **Where to find it:** Supabase Dashboard → Settings → API → Project API keys → `anon` `public`
- **From your info:** `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNldXRvY29pdmJpcm5rbXVxYnV3Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjIwODEwNTMsImV4cCI6MjA3NzY1NzA1M30.ygWHQrTDTtnMBAOvkW6sOR1cGDXDcfEaKxn3WIVyMXo`
- **Note:** This is the "anon, public" key from Legacy API keys

### 4. SUPABASE_SERVICE_KEY (Service Role Key)
- **What it is:** The service role key with full admin permissions
- **Where to find it:** Supabase Dashboard → Settings → API → Project API keys → `service_role`
- **From your info:** `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNldXRvY29pdmJpcm5rbXVxYnV3Iiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc2MjA4MTA1MywiZXhwIjoyMDc3NjU3MDUzfQ.Y10HpxgWp7PApcGms0kmT1wp-JW7cjOeyv37LN311Wc`
- **⚠️ IMPORTANT:** Keep this secret! Never commit it to git or expose it in frontend code.
- **Why we need it:** Required for storage operations and RPC calls (vector search)

## Example .env File

```env
# OpenAI API Key
OPENAI_API_KEY=sk-your-actual-openai-key-here

# Supabase Configuration
SUPABASE_URL=https://ceutocoivbirkmuqbuw.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNldXRvY29pdmJpcm5rbXVxYnV3Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjIwODEwNTMsImV4cCI6MjA3NzY1NzA1M30.ygWHQrTDTtnMBAOvkW6sOR1cGDXDcfEaKxn3WIVyMXo
SUPABASE_SERVICE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNldXRvY29pdmJpcm5rbXVxYnV3Iiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc2MjA4MTA1MywiZXhwIjoyMDc3NjU3MDUzfQ.Y10HpxgWp7PApcGms0kmT1wp-JW7cjOeyv37LN311Wc
```

## About the Keys You Provided

You mentioned two types of keys:

1. **New Format Keys (sb_publishable_* and sb_secret_*):**
   - These are for newer Supabase SDK v2
   - The Python client we're using works with Legacy API keys (JWT tokens)
   - **Use the Legacy API keys instead**

2. **Legacy API Keys (JWT tokens):**
   - `anon, public` → Use for `SUPABASE_KEY`
   - `service_role` → Use for `SUPABASE_SERVICE_KEY`
   - **These are what you need!**

## Finding Your Supabase URL

1. Go to your Supabase Dashboard
2. Click on your project
3. Go to Settings → API
4. Find "Project URL" - it looks like: `https://xxxxx.supabase.co`
5. From your JWT token, I can see the project ref is `ceutocoivbirkmuqbuw`
6. So your URL is likely: `https://ceutocoivbirkmuqbuw.supabase.co`

## Verification

After setting up your `.env` file, verify it works:

```bash
cd backend
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('OPENAI_API_KEY:', '✅' if os.getenv('OPENAI_API_KEY') else '❌'); print('SUPABASE_URL:', os.getenv('SUPABASE_URL') or '❌'); print('SUPABASE_KEY:', '✅' if os.getenv('SUPABASE_KEY') else '❌'); print('SUPABASE_SERVICE_KEY:', '✅' if os.getenv('SUPABASE_SERVICE_KEY') else '❌')"
```

## Security Notes

- ✅ `.env` is in `.gitignore` - don't commit it to git
- ✅ Never expose `SUPABASE_SERVICE_KEY` in frontend
- ✅ Use `SUPABASE_KEY` (anon) for frontend if needed
- ✅ Keep `OPENAI_API_KEY` secret

