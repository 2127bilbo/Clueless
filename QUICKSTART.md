# Quick Start - Deploy in 10 Minutes

Get Treasure Inside running on Render.com in just 10 minutes!

## Prerequisites (2 minutes)
- [ ] GitHub account (sign up at https://github.com)
- [ ] Render account (sign up at https://render.com)

## Step 1: Push to GitHub (3 minutes)

Open PowerShell/Terminal in this directory and run:

```bash
# Navigate to project directory
cd "G:\Treasure Within\Treasure Inside"

# Initialize Git
git init
git add .
git commit -m "Initial commit: Book digitization app"

# Push to GitHub (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/treasure-inside.git
git branch -M main
git push -u origin main
```

**Note**: Replace `YOUR_USERNAME` with your actual GitHub username.

## Step 2: Deploy on Render (5 minutes)

### Option A: Blueprint (Automatic - Recommended)
1. Go to https://dashboard.render.com
2. Click **"New"** → **"Blueprint"**
3. Connect your GitHub account (if first time)
4. Select your `treasure-inside` repository
5. Click **"Apply"**
6. Wait 5-7 minutes for deployment

### Option B: Manual (If Blueprint fails)
1. **Create Database**:
   - New → PostgreSQL
   - Name: `treasure-inside-db`
   - Plan: Free
   - Create

2. **Create Web Service**:
   - New → Web Service
   - Connect repository
   - Name: `treasure-inside`
   - Runtime: Python 3
   - Build: `pip install -r requirements.txt`
   - Start: `gunicorn app:app`
   - Plan: Free

3. **Add Environment Variables**:
   - `SECRET_KEY`: (click Generate)
   - `DEBUG`: `false`
   - Link DATABASE_URL from database

4. **Add Disk**:
   - Name: `treasure-inside-disk`
   - Mount: `/opt/render/project/src/uploads`
   - Size: 10 GB

## Step 3: Access Your App (1 minute)

1. Wait for "Your service is live 🎉"
2. Click the URL: `https://treasure-inside-XXXX.onrender.com`
3. Test by creating a book!

## Troubleshooting

**Problem**: Tesseract not found
- **Fix**: Check build logs, ensure `Aptfile` was processed

**Problem**: Database connection error
- **Fix**: Verify `DATABASE_URL` is set in Environment tab

**Problem**: App is slow
- **Fix**: Normal on free tier - first request after idle takes 30-60s

## What's Next?

- 📖 Read full guide: `DEPLOYMENT_GUIDE.md`
- 📝 Check summary: `DEPLOYMENT_SUMMARY.md`
- 🔧 Configure environment: `.env.example`

## File Checklist

Before deploying, verify these files exist:
- [x] `app.py` - Main application
- [x] `requirements.txt` - Dependencies
- [x] `render.yaml` - Render config
- [x] `Aptfile` - System packages
- [x] `.gitignore` - Git exclusions
- [x] All templates in `templates/`
- [x] All static files in `static/`

## Done!

Your book digitization platform is now live and accessible from anywhere! 🚀

Share the URL with your team or use it yourself to digitize books.

---

**Need help?** Check `DEPLOYMENT_GUIDE.md` for detailed instructions.
