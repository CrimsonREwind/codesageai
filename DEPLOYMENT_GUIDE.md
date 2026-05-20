# AWS EC2 Deployment - CodeSage Django Application
## Static Files & Styling Fix Guide

### Problem Summary
Static files (CSS, JS, Images) were not being served by Nginx due to:
1. Incorrect STATIC_URL path (missing leading slash)
2. DEBUG mode still enabled in production
3. Nginx not configured to serve static files from STATIC_ROOT

---

## Step-by-Step Solution

### STEP 1: Collect Static Files (Run on EC2 instance)
```bash
cd /path/to/your/project  # Your CodeSage project directory
source venv/bin/activate   # Activate your virtual environment

# This will collect all static files into the 'assets' folder
python manage.py collectstatic --noinput
```

The `assets/` folder will now contain all your CSS, JS, and images from the `statics/` folder.

---

### STEP 2: Set Up Nginx Configuration

1. Copy the nginx_codesage.conf file to your EC2 instance:
```bash
scp nginx_codesage.conf ubuntu@13.51.177.139:/tmp/
```

2. On your EC2 instance, edit the file to set correct paths:
```bash
sudo nano /tmp/nginx_codesage.conf
```

Replace the following paths with your actual project paths:
- `/path/to/project/assets/` → Your actual STATIC_ROOT path (e.g., `/home/ubuntu/CodeSage/assets/`)
- `/path/to/project/media/` → Your actual MEDIA_ROOT path (e.g., `/home/ubuntu/CodeSage/media/`)

3. Move the config to Nginx sites-available:
```bash
sudo cp /tmp/nginx_codesage.conf /etc/nginx/sites-available/codesage
```

4. Remove default Nginx config (if it exists) to avoid conflicts:
```bash
sudo rm /etc/nginx/sites-enabled/default 2>/dev/null
```

5. Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/codesage /etc/nginx/sites-enabled/
```

6. Test Nginx configuration:
```bash
sudo nginx -t
```

Expected output:
```
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
```

7. Reload Nginx:
```bash
sudo systemctl reload nginx
```

---

### STEP 3: Restart Gunicorn

1. Stop the current Gunicorn process:
```bash
pkill gunicorn
# Or if using systemd:
sudo systemctl restart gunicorn
```

2. Start Gunicorn with the new config:
```bash
cd /path/to/your/project
source venv/bin/activate
gunicorn -c gunicorn_config.py CSAI.wsgi:application
```

Or create a systemd service file for auto-startup:
```bash
sudo nano /etc/systemd/system/gunicorn-codesage.service
```

Paste this content:
```ini
[Unit]
Description=Gunicorn daemon for CodeSage
After=network.target

[Service]
User=ubuntu
Group=ubuntu
WorkingDirectory=/path/to/your/project
ExecStart=/path/to/your/project/venv/bin/gunicorn \
    --workers 4 \
    --bind 127.0.0.1:8000 \
    CSAI.wsgi:application

[Install]
WantedBy=multi-user.target
```

Then enable and start it:
```bash
sudo systemctl daemon-reload
sudo systemctl enable gunicorn-codesage
sudo systemctl start gunicorn-codesage
```

---

### STEP 4: Fix Permissions (Important!)

```bash
# Allow Nginx to read static and media files
sudo chmod -R 755 /path/to/your/project/assets
sudo chmod -R 755 /path/to/your/project/media
sudo chown -R ubuntu:ubuntu /path/to/your/project
```

---

### STEP 5: Verify Everything Works

1. Check if static files are accessible:
```bash
curl http://13.51.177.139/statics/css/style.css
```

You should see CSS content, not a 404 error.

2. Check Nginx logs for errors:
```bash
sudo tail -f /var/log/nginx/error.log
```

3. Check Gunicorn logs:
```bash
sudo journalctl -u gunicorn-codesage -f
```

4. Visit your site:
```
http://13.51.177.139
```

CSS and styling should now be visible!

---

## Troubleshooting

### Issue: Still getting 404 for static files
**Solution:**
1. Verify STATIC_ROOT path exists and contains files:
   ```bash
   ls -la /path/to/project/assets/
   ```
2. Check Nginx error log: `sudo tail /var/log/nginx/error.log`
3. Verify `alias` path in Nginx config matches STATIC_ROOT

### Issue: CSS loads but looks broken
**Solution:**
1. Check browser DevTools (F12) Network tab for 404 errors
2. Verify file paths in CSS are correct (should be `/statics/...`)
3. Run `collectstatic` again: `python manage.py collectstatic --noinput`

### Issue: Permission denied errors
**Solution:**
```bash
sudo chown -R www-data:www-data /path/to/project/assets
sudo chmod -R 755 /path/to/project/assets
```

---

## Files Modified

1. **CSAI/settings.py**
   - Changed `STATIC_URL` from `'statics/'` to `'/statics/'`
   - Changed `DEBUG` from `True` to `False`
   - Fixed duplicate STATIC_URL line

2. **gunicorn_config.py** (new)
   - Production-ready Gunicorn configuration

3. **nginx_codesage.conf** (new)
   - Nginx configuration to serve static files and proxy to Gunicorn

---

## Important Security Notes

⚠️ **CRITICAL**: DEBUG = False is now set in settings.py
- Make sure SECRET_KEY is secure (should use environment variables)
- Add your domain/IP to ALLOWED_HOSTS
- Consider using environment variables for sensitive settings

---
