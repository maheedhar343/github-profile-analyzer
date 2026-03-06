# GitHub Profile Analyzer

A full-stack Flask web application that analyzes any GitHub developer profile in real time.

---

## Features

- Profile avatar, bio, location, followers
- Total repositories & stars
- Top 5 repositories by stars
- Language distribution chart (Chart.js doughnut)
- Developer insight summary
- Error handling (user not found, rate limits)

---

## Project Structure

```
github-profile-analyzer/
├── app.py                  # Flask entry point
├── requirements.txt        # Python dependencies
├── utils/
│   └── github_analyzer.py  # GitHub API logic
├── templates/
│   ├── index.html          # Home page
│   └── result.html         # Results dashboard
├── static/
│   ├── style.css           # Styles
│   └── script.js           # Frontend logic
└── README.md
```

---

## PART 1 - Run Locally

### Step 1: Install Python

Make sure Python 3.8+ is installed.

```
python --version
```

If not installed, download from: https://www.python.org/downloads/

---

### Step 2: (Optional but Recommended) Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it:
# On Windows:
venv\Scripts\activate

# On Mac/Linux:
source venv/bin/activate
```

---

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs: Flask, requests, gunicorn

---

### Step 4: Run the Application

```bash
python app.py
```

You should see:

```
* Running on http://127.0.0.1:5000
```

---

### Step 5: Open in Browser

Visit:

```
http://localhost:5000
```

Enter any GitHub username (e.g., `torvalds`, `gaearon`, `octocat`) and click Analyze.

---

## PART 2 - Deploy to Render (Cloud)

> NOTE: GitHub Pages only hosts static HTML/CSS/JS files.
> Flask (Python) requires a backend server. Use **Render.com** (free tier) instead.

---

### Step 1: Push Project to GitHub

```bash
# Initialize git repo inside the project folder
git init
git add .
git commit -m "Initial commit — GitHub Profile Analyzer"

# Create a new repo on GitHub (github.com → New repository)
# Then connect and push:
git remote add origin https://github.com/YOUR_USERNAME/github-profile-analyzer.git
git branch -M main
git push -u origin main
```

---

### Step 2: Create Account on Render

Go to: https://render.com
Click **"Get Started for Free"** and sign up (use GitHub login for easy access).

---

### Step 3: Create a New Web Service

1. From your Render dashboard, click **"New +"** → **"Web Service"**
2. Select **"Connect a repository"**
3. Authorize Render to access your GitHub
4. Select your `github-profile-analyzer` repository

---

### Step 4: Configure the Service

Fill in these settings:

| Setting                 | Value                               |
| ----------------------- | ----------------------------------- |
| **Name**          | github-profile-analyzer             |
| **Environment**   | Python 3                            |
| **Region**        | Any (Oregon is default)             |
| **Branch**        | main                                |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `gunicorn app:app`                |

Leave all other settings as default.

---

### Step 5: Deploy

Click **"Create Web Service"**.

Render will:

1. Clone your GitHub repository
2. Run `pip install -r requirements.txt`
3. Start the app with `gunicorn app:app`

Wait 2–3 minutes for the build to complete.

---

### Step 6: Access Your Live App

Your app will be available at:

```
https://github-profile-analyzer.onrender.com
```

(Render auto-generates this URL — you can see the exact URL in your dashboard)

---

## Auto-Deploy on Code Changes

Once connected, every time you push code to GitHub:

```bash
git add .
git commit -m "Update feature"
git push
```

Render will automatically rebuild and redeploy. ✅

---

## GitHub API Rate Limits

GitHub's public API allows:

- **60 requests/hour** without a token
- **5,000 requests/hour** with a personal access token

For production use, add a GitHub token:

1. Go to: https://github.com/settings/tokens
2. Generate a new classic token (no special scopes needed)
3. In `github_analyzer.py`, add to headers:
   ```python
   headers = {
       "Authorization": "token YOUR_TOKEN_HERE",
       "Accept": "application/vnd.github.v3+json"
   }
   ```

---

## Troubleshooting

| Problem                        | Solution                                                                       |
| ------------------------------ | ------------------------------------------------------------------------------ |
| `ModuleNotFoundError: flask` | Run `pip install -r requirements.txt`                                        |
| Port already in use            | Run `python app.py` and check a different port, or kill existing process     |
| GitHub user not found          | Double-check the username spelling                                             |
| API rate limit                 | Wait 1 hour or add a GitHub token                                              |
| Render build fails             | Check build logs in Render dashboard; verify `requirements.txt` is committed |
