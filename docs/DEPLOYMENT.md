# Deployment Guide - DNA.cm MVP

This guide covers deploying the DNA.cm platform to production.

## Prerequisites

- Supabase account with project created
- OpenAI API key
- Railway/Render/Vercel accounts (or similar hosting)
- Domain name (optional)

---

## 1. Supabase Setup

### 1.1 Create Supabase Project

1. Go to [supabase.com](https://supabase.com) and create a new project
2. Note your project URL and API keys (anon key and service role key)

### 1.2 Set Up Database Schema

1. In Supabase dashboard, go to SQL Editor
2. Run the SQL script from `backend/database/schema.sql`
3. Verify tables are created: `industry_prompts`, `documents`

### 1.3 Create Storage Bucket

1. Go to Storage in Supabase dashboard
2. Create a new bucket named `documents`
3. Set it to **Public** if you want public URLs, or **Private** with RLS
4. Configure bucket policies as needed

### 1.4 Enable pgvector Extension

The schema script includes this, but verify in Supabase dashboard:
- Go to Database → Extensions
- Ensure `vector` extension is enabled

---

## 2. Backend Deployment

### 2.1 Railway Deployment

1. **Install Railway CLI** (optional, or use web dashboard):
```bash
npm i -g @railway/cli
railway login
```

2. **Initialize Project:**
```bash
cd backend
railway init
```

3. **Set Environment Variables:**
```bash
railway variables set OPENAI_API_KEY=your_key
railway variables set SUPABASE_URL=your_url
railway variables set SUPABASE_KEY=your_anon_key
railway variables set SUPABASE_SERVICE_KEY=your_service_key
```

4. **Deploy:**
```bash
railway up
```

5. **Get Backend URL:**
- Railway provides a URL like `https://your-app.railway.app`
- Note this for frontend configuration

### 2.2 Render Deployment

1. **Create New Web Service** in Render dashboard
2. **Connect GitHub repository**
3. **Configure:**
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - Environment: Python 3
4. **Set Environment Variables** in dashboard
5. **Deploy**

### 2.3 Alternative: Docker Deployment

Create `backend/Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Deploy to any container platform (Railway, Fly.io, etc.)

---

## 3. Frontend Deployment

### 3.1 Vercel Deployment (Recommended)

1. **Install Vercel CLI:**
```bash
npm i -g vercel
```

2. **Deploy:**
```bash
cd frontend
vercel
```

3. **Set Environment Variables:**
```bash
vercel env add NEXT_PUBLIC_API_URL
vercel env add NEXT_PUBLIC_SUPABASE_URL
vercel env add NEXT_PUBLIC_SUPABASE_ANON_KEY
```

4. **Redeploy** to apply environment variables

### 3.2 Railway Frontend Deployment

1. **Create New Service** in Railway
2. **Connect GitHub** or upload code
3. **Set Root Directory** to `frontend`
4. **Configure:**
   - Build Command: `npm install && npm run build`
   - Start Command: `npm start`
5. **Set Environment Variables**
6. **Deploy**

### 3.3 Alternative: Static Export

If using static export:
```bash
cd frontend
npm run build
# Upload `out` directory to hosting
```

---

## 4. Environment Variables Configuration

### Backend (.env or hosting platform variables)

```env
OPENAI_API_KEY=sk-...
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
SUPABASE_SERVICE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### Frontend (Environment Variables)

```env
NEXT_PUBLIC_API_URL=https://your-backend.railway.app
NEXT_PUBLIC_SUPABASE_URL=https://xxx.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Note:** `NEXT_PUBLIC_*` variables are exposed to the browser. Don't put secrets here.

---

## 5. Domain Configuration (Optional)

### 5.1 Custom Domain for Backend

1. In Railway/Render dashboard, add custom domain
2. Update DNS records as instructed
3. Update frontend `NEXT_PUBLIC_API_URL` to use custom domain

### 5.2 Custom Domain for Frontend

1. In Vercel/Railway, add custom domain
2. Configure DNS (CNAME or A record)
3. SSL certificate is automatically provisioned

---

## 6. Post-Deployment Checklist

- [ ] Backend API accessible at `/docs` (Swagger UI)
- [ ] Frontend loads and connects to backend
- [ ] File upload works (test with small file)
- [ ] Chat interface responds
- [ ] Vector search returns results
- [ ] Admin panel can save industry prompts
- [ ] CORS configured correctly
- [ ] Environment variables set
- [ ] Error logging working
- [ ] Database connections stable

---

## 7. Monitoring Setup

### 7.1 Health Check Endpoint

Add to backend:
```python
@app.get("/health")
async def health():
    return {"status": "healthy"}
```

Monitor at: `https://your-api.com/health`

### 7.2 Error Tracking

Consider adding:
- **Sentry** for error tracking
- **LogRocket** for session replay
- **Uptime Robot** for uptime monitoring

---

## 8. Production Optimizations

### 8.1 Backend

- Enable connection pooling
- Add rate limiting
- Implement caching (Redis optional)
- Add request logging
- Set up automated backups

### 8.2 Frontend

- Enable Next.js Image Optimization
- Configure CDN for static assets
- Add analytics (optional)
- Enable compression
- Set up error boundaries

### 8.3 Database

- Enable Supabase backups
- Monitor query performance
- Optimize vector indexes
- Set up Row Level Security (RLS)

---

## 9. Troubleshooting

### Backend Issues

**Connection errors:**
- Verify Supabase URL and keys
- Check firewall rules
- Verify database exists

**Vector search not working:**
- Ensure pgvector extension enabled
- Verify `match_documents` function exists
- Check embedding dimensions (1536)

### Frontend Issues

**API connection errors:**
- Verify `NEXT_PUBLIC_API_URL` is correct
- Check CORS configuration
- Verify backend is running

**File upload fails:**
- Check Supabase Storage bucket permissions
- Verify file size limits
- Check CORS on storage bucket

---

## 10. Rollback Procedure

1. **Backend:** Revert to previous deployment in hosting dashboard
2. **Frontend:** Revert to previous build
3. **Database:** Use Supabase point-in-time recovery if needed
4. **Rollback environment variables** if changed

---

## 11. Cost Monitoring

Monitor costs for:
- OpenAI API usage (tokens)
- Supabase usage (database, storage, bandwidth)
- Hosting platform usage

Set up billing alerts where possible.

---

## Support

For deployment issues, refer to:
- Platform-specific documentation
- Supabase documentation
- OpenAI API documentation

