# Treasure Inside - Complete Deployment Guide

This is a comprehensive guide to deploy the Treasure Inside book digitization platform to Render.com.

## What This Application Does

Treasure Inside is a Flask web application that allows you to:
- Take photos of physical book pages with your phone
- Upload them to a web server
- Automatically extract text using OCR (Optical Character Recognition)
- Edit and correct the extracted text
- Export to Microsoft Word documents
- Print or share digitized books

## Files and Structure

### Core Application Files
- `app.py` - Main Flask application with all routes
- `config.py` - Configuration for production and development
- `models.py` - Database models (Book, Page, AppSettings)
- `book_manager.py` - Book and page management logic
- `image_processor.py` - Image enhancement for better OCR
- `ocr_engine.py` - Tesseract OCR integration
- `export_handler.py` - Word document export functionality
- `print_handler.py` - Print preview generation
- `translation_service.py` - Text translation features

### Frontend Files
- `templates/` - HTML templates (Jinja2)
- `static/css/main.css` - Stylesheet
- `static/js/app.js` - Client-side JavaScript

### Configuration Files
- `requirements.txt` - Python dependencies
- `render.yaml` - Render.com Blueprint configuration
- `Aptfile` - System packages (Tesseract OCR)
- `.gitignore` - Files to exclude from Git
- `.env.example` - Environment variable template

### Data Directories
- `database/` - SQLite database (local only)
- `uploads/original/` - Original uploaded images
- `uploads/processed/` - Processed images for OCR
- `exports/` - Generated Word documents

## Prerequisites

### Required Accounts
1. **GitHub Account** - Free at https://github.com
2. **Render Account** - Free at https://render.com

### Local Development (Optional)
- Python 3.11 or higher
- Git for version control
- Tesseract OCR installed locally

## Step-by-Step Deployment

### Phase 1: Push to GitHub

#### 1.1 Create GitHub Repository
1. Go to https://github.com/new
2. Repository name: `treasure-inside` (or your choice)
3. Make it **Public** or **Private** (both work with Render)
4. **DO NOT** initialize with README (we have our own)
5. Click "Create repository"

#### 1.2 Initialize Git Locally
Open terminal/command prompt and navigate to the Treasure Inside directory:

```bash
cd "G:\Treasure Within\Treasure Inside"
```

Initialize Git and make first commit:

```bash
git init
git add .
git commit -m "Initial commit: Ready for Render deployment"
```

#### 1.3 Push to GitHub
Connect your local repository to GitHub (replace YOUR_USERNAME):

```bash
git remote add origin https://github.com/YOUR_USERNAME/treasure-inside.git
git branch -M main
git push -u origin main
```

You'll be prompted for GitHub credentials. After success, your code is on GitHub!

### Phase 2: Deploy on Render.com

#### 2.1 Create Render Account
1. Go to https://render.com
2. Sign up with GitHub (recommended) or email
3. Verify your email if required

#### 2.2 Deploy Using Blueprint (Recommended)

This method uses the `render.yaml` file to automatically configure everything.

1. **Go to Dashboard**: https://dashboard.render.com
2. **Click "New"** → **"Blueprint"**
3. **Connect GitHub**:
   - Click "Connect account" if first time
   - Authorize Render to access your repositories
4. **Select Repository**: Choose `treasure-inside`
5. **Review Configuration**:
   - Render detects `render.yaml`
   - Shows: Web Service + PostgreSQL Database
6. **Click "Apply"**

Render will now:
- Create PostgreSQL database
- Create web service
- Install Python dependencies
- Install Tesseract OCR via Aptfile
- Deploy your application

**Deployment takes 5-10 minutes.**

#### 2.3 Manual Deployment (Alternative)

If Blueprint doesn't work, deploy manually:

##### A. Create PostgreSQL Database
1. Click "New" → "PostgreSQL"
2. Name: `treasure-inside-db`
3. Database: `bookdigitizer`
4. User: `bookdigitizer`
5. Region: Choose closest to you
6. Plan: **Free**
7. Click "Create Database"
8. **Wait for database to be ready** (1-2 minutes)

##### B. Create Web Service
1. Click "New" → "Web Service"
2. Connect your GitHub repository
3. Configure:
   - **Name**: `treasure-inside`
   - **Region**: Same as database
   - **Branch**: `main`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
4. **Plan**: Free
5. Click "Create Web Service"

##### C. Configure Environment Variables
In your web service settings, go to "Environment" tab and add:

| Key | Value | Notes |
|-----|-------|-------|
| `PYTHON_VERSION` | `3.11.0` | Specifies Python version |
| `SECRET_KEY` | Click "Generate" | Random secure key |
| `DEBUG` | `false` | Production mode |
| `OCR_LANGUAGE` | `eng` | English OCR |

##### D. Link Database
1. In web service "Environment" tab
2. Click "Add Environment Variable"
3. Select "Add from Database"
4. Choose `treasure-inside-db`
5. Select `DATABASE_URL`
6. Save

##### E. Add Persistent Storage
1. In web service settings, go to "Disks"
2. Click "Add Disk"
3. Configure:
   - **Name**: `treasure-inside-disk`
   - **Mount Path**: `/opt/render/project/src/uploads`
   - **Size**: `10 GB` (free tier)
4. Save

### Phase 3: Verify Deployment

#### 3.1 Check Deployment Status
1. Go to your web service dashboard
2. Watch the "Logs" tab
3. Look for:
   ```
   ==> Downloading dependencies
   ==> Building application
   ==> Starting service
   ```
4. Wait for: `Your service is live 🎉`

#### 3.2 Access Your Application
1. Render provides a URL: `https://treasure-inside-XXXX.onrender.com`
2. Click the URL or copy to browser
3. You should see the Treasure Inside home page

#### 3.3 Test Basic Functionality
1. **Create a Book**: Click "New Book", enter title
2. **Check Settings**: Go to Settings page, verify Tesseract is detected
3. **Upload Test**: Try uploading a sample image

### Phase 4: Troubleshooting

#### Database Connection Errors
**Symptom**: "Unable to connect to database"

**Solution**:
1. Verify `DATABASE_URL` is set in Environment
2. Check database is "Available" (not "Creating")
3. Restart web service: Settings → Manual Deploy → Deploy

#### Tesseract Not Found
**Symptom**: "Tesseract is not installed"

**Solution**:
1. Verify `Aptfile` exists in repository
2. Check build logs for: "Installing system dependencies"
3. Ensure Aptfile contains:
   ```
   tesseract-ocr
   tesseract-ocr-eng
   ```
4. Redeploy if needed

#### Upload Failures
**Symptom**: "Failed to save file"

**Solution**:
1. Check disk is mounted: Settings → Disks
2. Verify mount path: `/opt/render/project/src/uploads`
3. Restart service after adding disk

#### Application Won't Start
**Symptom**: "Failed to start"

**Solution**:
1. Check logs for error messages
2. Common issues:
   - Missing `SECRET_KEY` - add it in Environment
   - Import errors - verify `requirements.txt` is complete
   - Port conflicts - ensure start command is `gunicorn app:app`

#### Slow Performance
**Symptom**: App is slow or times out

**Solution**:
- Free tier spins down after inactivity
- First request after idle takes 30-60 seconds
- Consider upgrading to paid tier for always-on service

## Post-Deployment Configuration

### Custom Domain (Optional)
1. Go to web service → Settings
2. Click "Custom Domains"
3. Add your domain
4. Update DNS records as instructed

### Environment Variables
To change settings without redeploying:
1. Go to Environment tab
2. Modify variables
3. Service auto-restarts with new values

### Monitoring
1. Enable notifications: Settings → Notifications
2. Monitor logs: Logs tab shows real-time output
3. Check metrics: Metrics tab shows CPU/memory usage

## Maintenance

### Updating the Application
When you make code changes:

```bash
cd "G:\Treasure Within\Treasure Inside"
git add .
git commit -m "Description of changes"
git push origin main
```

Render automatically detects changes and redeploys.

### Database Backups
Free tier doesn't include automatic backups.

**Manual Backup**:
1. Go to database → Settings
2. Find connection details
3. Use `pg_dump` to backup:
   ```bash
   pg_dump [DATABASE_URL] > backup.sql
   ```

### Scaling
As your usage grows:
1. **Upgrade Web Service**: More CPU/RAM
2. **Upgrade Database**: More storage/connections
3. **Increase Disk**: More space for uploads

## Security Considerations

### Production Checklist
- [x] `DEBUG=false` in production
- [x] Strong `SECRET_KEY` (auto-generated)
- [x] PostgreSQL (not SQLite)
- [x] HTTPS enabled (automatic on Render)
- [ ] Regular database backups
- [ ] Monitor error logs

### User Access
- No built-in authentication by default
- Consider adding login system for multi-user scenarios
- Use Render's IP allowlisting if needed

## Cost Breakdown

### Free Tier Limits
- **Web Service**: 750 hours/month, spins down after 15 min idle
- **PostgreSQL**: 1GB storage, 97 connection limit
- **Disk**: 10GB persistent storage
- **Bandwidth**: Unmetered

### When to Upgrade
- Need 24/7 uptime → Paid web service ($7/month)
- Large database → Paid database plan ($7/month)
- Many concurrent users → Higher tier web service

## Support and Resources

### Documentation
- Render Docs: https://render.com/docs
- Flask Docs: https://flask.palletsprojects.com
- Tesseract OCR: https://github.com/tesseract-ocr/tesseract

### Common Issues
Check `README.md` for troubleshooting guide.

### Getting Help
1. Check Render logs first
2. Review build/deploy logs
3. Test locally with same environment variables
4. Render community forum: https://community.render.com

## Summary

You now have:
✅ A fully functional book digitization platform
✅ Deployed on Render.com
✅ Accessible from anywhere via HTTPS
✅ PostgreSQL database for data persistence
✅ OCR capability via Tesseract
✅ Persistent storage for uploads

Your application URL: `https://treasure-inside-XXXX.onrender.com`

Next steps:
1. Share the URL with users
2. Test OCR with real book pages
3. Export books to Word documents
4. Monitor usage and performance

Congratulations on your deployment! 🎉
