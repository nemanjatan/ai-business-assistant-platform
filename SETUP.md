# Setup Guide - DNA.cm MVP

Quick start guide to get the MVP running locally.

## Prerequisites

- Python 3.11+
- Node.js 18+ and npm
- Supabase account
- OpenAI API key

## Step-by-Step Setup

### 1. Clone and Navigate

```bash
cd ai-business-assistant-platform
```

### 2. Set Up Supabase

1. **Create Supabase Project:**
   - Go to [supabase.com](https://supabase.com)
   - Create a new project
   - Wait for project to be ready

2. **Set Up Database:**
   - Go to SQL Editor in Supabase dashboard
   - Copy and run the SQL from `backend/database/schema.sql`
   - Verify tables `industry_prompts` and `documents` exist

3. **Create Storage Bucket:**
   - Go to Storage in Supabase dashboard
   - Click "New bucket"
   - Name: `documents`
   - Make it **Public** (or configure RLS if you prefer private)
   - Click "Create bucket"

4. **Get Your Credentials:**
   - Go to Settings → API
   - Copy:
     - Project URL
     - `anon` key
     - `service_role` key (keep this secret!)

### 3. Set Up Backend

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env

# Edit .env with your credentials
# OPENAI_API_KEY=sk-your-key-here
# SUPABASE_URL=https://xxx.supabase.co
# SUPABASE_KEY=your-anon-key
# SUPABASE_SERVICE_KEY=your-service-key
```

**Edit `.env` file** with your actual credentials.

**Start the backend:**
```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`
API docs at `http://localhost:8000/docs`

### 4. Set Up Frontend

```bash
cd ../frontend

# Install dependencies
npm install

# Copy environment template
cp .env.local.example .env.local

# Edit .env.local with your backend URL and Supabase credentials
# NEXT_PUBLIC_API_URL=http://localhost:8000
# NEXT_PUBLIC_SUPABASE_URL=https://xxx.supabase.co
# NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key
```

**Edit `.env.local` file** with your actual values.

**Start the frontend:**
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

### 5. Test the Application

1. **Open** `http://localhost:3000` in your browser
2. **Select an industry** (e.g., Contractor, Lawyer, Therapist)
3. **Upload a test file** (PDF or DOCX)
4. **Chat with the AI** about your uploaded document

### 6. Set Up Admin Panel (Optional)

1. Click "Show Admin Panel" on the homepage
2. Select an industry
3. Edit or create a system prompt
4. Click "Save Industry Prompt"

## Troubleshooting

### Backend Issues

**"Module not found" errors:**
```bash
cd backend
pip install -r requirements.txt
```

**Supabase connection errors:**
- Verify your `.env` file has correct credentials
- Check that Supabase project is active
- Verify database schema is set up

**Vector search not working:**
- Ensure `pgvector` extension is enabled in Supabase
- Verify `match_documents` function exists (run schema.sql again)

### Frontend Issues

**"Cannot connect to API":**
- Verify backend is running on port 8000
- Check `NEXT_PUBLIC_API_URL` in `.env.local`
- Check CORS settings in backend

**File upload fails:**
- Verify Supabase Storage bucket `documents` exists
- Check bucket is public or RLS is configured
- Check file size (max 10MB)

**Build errors:**
```bash
cd frontend
rm -rf node_modules .next
npm install
npm run dev
```

## Next Steps

- Read `docs/TECHNICAL_SPECIFICATION.md` for architecture details
- Read `docs/DEPLOYMENT.md` for production deployment
- Customize industry prompts via Admin Panel
- Test with different document types

## Support

If you encounter issues:
1. Check the error messages in browser console (F12)
2. Check backend logs in terminal
3. Verify all environment variables are set correctly
4. Ensure Supabase project is active and accessible

