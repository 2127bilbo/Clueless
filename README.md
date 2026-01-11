# Treasure Inside - Book Digitization Platform

A Flask-based web application for digitizing physical books through OCR (Optical Character Recognition). Upload photos of book pages, automatically extract text, and export to Word documents.

## Features

- **Book Management**: Create and organize digital books with metadata
- **Photo Upload**: Upload multiple pages at once from your phone or computer
- **Image Processing**: Automatic image enhancement for better OCR results
- **OCR Text Extraction**: Powered by Tesseract OCR with readability scoring
- **Text Editing**: Review and edit extracted text
- **Export to Word**: Generate formatted Word documents with or without images
- **Print Support**: Print selected pages or entire books
- **Search**: Full-text search across all books

## Tech Stack

- **Backend**: Flask (Python)
- **Database**: PostgreSQL (production) / SQLite (development)
- **OCR**: Tesseract OCR
- **Image Processing**: OpenCV, Pillow
- **Document Export**: python-docx

## Deployment on Render.com

### Prerequisites

1. A GitHub account
2. A Render.com account (free tier available)

### Step 1: Push to GitHub

1. Create a new repository on GitHub (e.g., `treasure-inside`)
2. Initialize git in this directory:
   ```bash
   cd "G:\Treasure Within\Treasure Inside"
   git init
   git add .
   git commit -m "Initial commit: Book digitization app ready for deployment"
   ```
3. Connect to your GitHub repository:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/treasure-inside.git
   git branch -M main
   git push -u origin main
   ```

### Step 2: Deploy on Render

#### Option A: Using render.yaml (Recommended)

1. Go to [Render Dashboard](https://dashboard.render.com/)
2. Click "New" → "Blueprint"
3. Connect your GitHub repository
4. Render will automatically detect `render.yaml` and configure:
   - Web Service (Flask app)
   - PostgreSQL Database
   - Environment variables
   - Disk storage for uploads

#### Option B: Manual Setup

1. **Create PostgreSQL Database**:
   - Click "New" → "PostgreSQL"
   - Name: `treasure-inside-db`
   - Plan: Free
   - Create Database

2. **Create Web Service**:
   - Click "New" → "Web Service"
   - Connect your GitHub repository
   - Configure:
     - **Name**: `treasure-inside`
     - **Runtime**: Python 3
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `gunicorn app:app`
     - **Plan**: Free

3. **Add Environment Variables**:
   - `DATABASE_URL`: (Auto-filled when you link the database)
   - `SECRET_KEY`: Generate a secure random key
   - `OCR_LANGUAGE`: `eng` (or your preferred language)
   - `DEBUG`: `false`
   - `PYTHON_VERSION`: `3.11.0`

4. **Add Disk Storage**:
   - In your web service settings, go to "Disks"
   - Add disk: Name `treasure-inside-disk`, Mount Path `/opt/render/project/src/uploads`, Size `10GB`

5. **Link Database**:
   - In web service settings, go to "Environment"
   - Add environment variable from database (DATABASE_URL)

### Step 3: Enable System Dependencies

Render needs to install Tesseract OCR. The `Aptfile` in the repository tells Render to install:
- `tesseract-ocr`
- `tesseract-ocr-eng`
- `libtesseract-dev`
- `libleptonica-dev`

Render automatically detects and processes the `Aptfile` during deployment.

### Step 4: Access Your Application

After deployment completes (5-10 minutes):
1. Render will provide a URL like: `https://treasure-inside.onrender.com`
2. Visit the URL to access your book digitization platform
3. The application is now accessible from anywhere online!

## Environment Variables

Create a `.env` file for local development (use `.env.example` as template):

```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=postgresql://user:password@localhost/bookdigitizer
DEBUG=true
OCR_LANGUAGE=eng
PORT=5000
```

## Local Development

### Prerequisites

- Python 3.11+
- Tesseract OCR installed on your system
- PostgreSQL (optional, SQLite works for development)

### Setup

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Install Tesseract OCR:
   - **Ubuntu/Debian**: `sudo apt-get install tesseract-ocr tesseract-ocr-eng`
   - **macOS**: `brew install tesseract`
   - **Windows**: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)

4. Set up environment variables (copy `.env.example` to `.env` and customize)

5. Run the application:
   ```bash
   python app.py
   ```

6. Access at `http://localhost:5000`

## Usage

1. **Create a Book**: Click "New Book" and enter metadata
2. **Upload Photos**: Take photos of book pages and upload them
3. **Process OCR**: Extract text from uploaded images
4. **Review & Edit**: Check extracted text and make corrections
5. **Export**: Download as Word document
6. **Print**: Print selected pages or entire book

## Database Migrations

If you modify the database schema:

1. The app automatically creates tables on first run via `db.create_all()`
2. For production migrations, consider using Flask-Migrate

## File Storage

- **Uploads**: Stored in `/uploads` directory (persisted on Render disk)
- **Exports**: Stored in `/exports` directory
- **Database**: PostgreSQL on Render, SQLite for local dev

## Troubleshooting

### OCR Not Working

- Verify Tesseract is installed: Check Settings page
- Ensure `TESSERACT_CMD` environment variable is correct
- Check that language data files are installed

### Database Connection Issues

- Verify `DATABASE_URL` is set correctly
- Check database is running and accessible
- Review Render logs for connection errors

### Upload Failures

- Check file size limits (50MB max)
- Verify disk storage is properly mounted on Render
- Ensure uploads directory has write permissions

## Production Considerations

1. **Set SECRET_KEY**: Use a strong, random secret key
2. **Disable DEBUG**: Set `DEBUG=false` in production
3. **Use PostgreSQL**: SQLite is not suitable for production
4. **Backups**: Regular database backups recommended
5. **Monitoring**: Enable Render's monitoring and alerts
6. **Scaling**: Consider upgrading from free tier for better performance

## License

This project is for educational and personal use.

## Support

For issues or questions:
1. Check the Render deployment logs
2. Review application logs in Settings
3. Verify all environment variables are set correctly

## Contributing

This is a deployment-ready version of the Treasure Within book digitization platform, configured specifically for cloud deployment on Render.com.
