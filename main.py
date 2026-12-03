import os
import re
import imaplib
import email
import base64
import asyncio
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from playwright.async_api import async_playwright

app = FastAPI()

browser_lock = asyncio.Lock()

# --- DEPLOY CLICK VARIABLE CHECK ---
@app.on_event("startup")
async def startup_event():
    deploy_click = os.getenv("DEPLOY_CLICK", "Not Set")
    print(f"==================================================")
    print(f"[+] Server Starting... DEPLOY_CLICK value is: {deploy_click}")
    print(f"==================================================")
# -----------------------------------

HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Multi-Tool Dashboard</title>
<style>
    body{ font-family:Arial,sans-serif; background:#0f172a; color:#f8fafc; padding:20px; margin:0; } 
    .container{ max-width:520px; margin:auto; background:#1e293b; padding:20px; border-radius:12px; box-shadow:0 10px 25px rgba(0,0,0,.5); margin-bottom: 30px;} 
    h2{ margin-top:0; font-size:22px; text-align: center; }
    input{ width:100%; padding:10px; margin-bottom:10px; box-sizing:border-box; border:none; border-radius:8px; font-size:16px; background: #0f172a; color: white;} 
    button{ padding:10px 15px; margin:4px; border:none; border-radius:8px; background:#3b82f6; color:#fff; cursor:pointer; font-size:14px; font-weight: 600;} 
    button:hover{ filter: brightness(1.2); } 
    .btn-green { background: #10b981; }
    hr { border: 0; border-top: 1px solid #334155; margin: 20px 0; }
    .otp-box { font-size: 36px; font-weight: bold; background: #0f172a; padding: 20px; border-radius: 8px; margin-bottom: 20px; color: #3b82f6; letter-spacing: 5px; text-align: center;}
    .api-container { display: flex; gap: 10px; align-items: center; margin-bottom: 10px;}
    .api-container input { margin-bottom: 0; }
    
    #screenshotBox { display: none; margin-top: 15px; text-align: center; background: #0f172a; padding: 10px; border-radius: 8px; }
    #screenshotBox img { max-width: 100%; border-radius: 4px; border: 1px solid #334155; }
</style>
</head>
<body>

<div class="container">
    <h2>Microsoft OTP Fetcher</h2>
    <div class="otp-box" id="otpDisplay">----</div>
    <button onclick="fetchOTP()" style="width: 100%; padding: 15px; font-size: 16px;" id="refreshBtn">Refresh Latest OTP</button>
    <button onclick="copyOTP()" style="width: 100%; padding: 15px; font-size: 16px; display: none; background: #10b981;" id="copyOtpBtn">Copy OTP</button>
    <div id="otpStatus" style="margin-top:10px; text-align:center; color:#94a3b8;">Click refresh to check.</div>
</div>

<div class="container">
    <h2>Email Generator</h2>
    <input type="text" id="emailPart" placeholder="Username...">
    <div style="display: flex; gap: 5px; flex-wrap: wrap;">
        <button onclick="nextEmail()" class="btn-green" id="nextBtn">Next & Check</button>
        <button onclick="copyPart()">Copy User</button>
        <button onclick="copyDomain()">Copy Email</button>
        <button onclick="copyPass()">Copy Pass</button>
    </div>
    <hr>
    <h3>Random Name</h3>
    <input type="text" id="firstName" placeholder="First Name">
    <input type="text" id="lastName" placeholder="Last Name">
    <div style="display: flex; gap: 5px; flex-wrap: wrap;">
        <button onclick="randomName()">Generate Name</button>
        <button onclick="copyFirst()">Copy First</button>
        <button onclick="copyLast()">Copy Last</button>
        <button onclick="copyFull()">Copy Full</button>
    </div>
    <hr>
    <h3>API</h3>
    <div class="api-container">
        <input type="text" id="api" placeholder="Paste API Key...">
        <button onclick="pasteApi()" class="btn-green">Paste</button>
    </div>
    <button onclick="downloadTxt()" style="width: 100%; margin-top: 10px;">Download TXT</button>
    <div id="emailStatus" style="margin-top:10px; text-align:center; color:#94a3b8;"></div>
    
    <div id="screenshotBox">
        <h4 style="margin: 0 0 10px 0; color: #f59e0b;">⚠️ Browser Screenshot:</h4>
        <img id="screenshotImg" src="" alt="Outlook Page">
    </div>
</div>

<script>
    let currentOTP = "";
    async function fetchOTP() {
        const btn = document.getElementById('refreshBtn');
        const display = document.getElementById('otpDisplay');
        const copyBtn = document.getElementById('copyOtpBtn');
        const status = document.getElementById('otpStatus');
        btn.disabled = true; status.innerText = "Scanning emails..."; display.innerText = "----"; copyBtn.style.display = 'none'; currentOTP = "";
        try {
            const res = await fetch('/api/fetch-otp');
            const data = await res.json();
            if(data.status === "success") {
                currentOTP = data.otp; display.innerText = currentOTP; display.style.color = "#3b82f6"; copyBtn.style.display = 'block'; status.innerText = "OTP Found!";
            } else {
                display.innerText = "ERROR"; display.style.color = "#ef4444"; status.innerText = data.message;
            }
        } catch(e) {
            display.innerText = "ERROR"; display.style.color = "#ef4444"; status.innerText = "Network error";
        } finally { btn.disabled = false; }
    }
    function copyOTP() {
        if(!currentOTP) return;
        navigator.clipboard.writeText(currentOTP).then(() => {
            document.getElementById('copyOtpBtn').innerText = "Copied!";
            setTimeout(() => { document.getElementById('copyOtpBtn').innerText = "Copy OTP"; }, 2000);
        });
    }

    const firstNames=[ "James","John","Robert","Michael","William","David","Joseph","Thomas","Daniel","Matthew","Anthony","Christopher","Andrew","Joshua","Ryan","Kevin","Brian","Jason","Justin","Brandon","Jacob","Logan","Noah","Liam","Ethan","Lucas","Nathan","Samuel","Adam","Jack","Oliver","Henry","Leo","Charles","Isaac","Luke","Aaron","Owen","Dylan","Hunter","Caleb","Nathaniel","Evan","Gabriel","Connor","Aiden","Mason","Wyatt","Ezra","Hudson","Jonathan","Landon","Grayson","Nicholas","Carter","Julian" ]; 
    const lastNames=[ "Smith","Johnson","Williams","Brown","Jones","Garcia","Miller","Davis","Wilson","Anderson","Taylor","Thomas","Moore","Martin","Jackson","White","Harris","Clark","Lewis","Walker","Hall","Allen","Young","King","Scott","Green","Baker","Nelson","Carter","Hill","Cooper","Turner","Ward","Morgan","Parker","Adams","Mitchell","Cook","Bailey","Rivera","Richardson","Cox","Howard","Peterson","Brooks","Gray","Watson","Bell","Kelly","Wrech","Krek","Stevens","Murray","Freeman","Wells","Webb","Simpson","Marshall","Owens" ]; 

    async function nextEmail() {
        const nextBtn = document.getElementById('nextBtn');
        const emailStatus = document.getElementById('emailStatus');
        const screenshotBox = document.getElementById('screenshotBox');
        
        nextBtn.disabled = true; nextBtn.innerText = "Checking..."; screenshotBox.style.display = "none";
        
        randomName();
        let first = document.getElementById("firstName").value.toLowerCase();
        let last = document.getElementById("lastName").value.toLowerCase();
        
        let mode = Math.floor(Math.random() * 3);
        let newEmailPart = "";
        
        if (mode === 0) {
            let num = Math.floor(10000 + Math.random() * 899999);
            newEmailPart = first + last + num;
        } else if (mode === 1) {
            let num1 = Math.floor(10 + Math.random() * 89);
            let num2 = Math.floor(1000 + Math.random() * 8999);
            newEmailPart = first + num1 + last + num2;
        } else {
            let num1 = Math.floor(100 + Math.random() * 899);
            let num2 = Math.floor(100 + Math.random() * 899);
            newEmailPart = first + num1 + last + num2;
        }
        
        document.getElementById("emailPart").value = newEmailPart;
        emailStatus.innerText = "Queue me wait kar raha hai..."; emailStatus.style.color = "#3b82f6";
        
        try {
            const res = await fetch('/api/check-outlook?email_prefix=' + newEmailPart);
            const data = await res.json();
            
            if(data.status === "success") {
                if(data.available) {
                    emailStatus.innerText = "✅ " + newEmailPart + "@outlook.com is AVAILABLE!";
                    emailStatus.style.color = "#10b981";
                } else {
                    emailStatus.innerText = "❌ " + newEmailPart + "@outlook.com is ALREADY TAKEN.";
                    emailStatus.style.color = "#ef4444";
                }
            } else {
                emailStatus.innerText = "⚠️ " + data.message;
                emailStatus.style.color = "#f59e0b";
            }
            
            if(data.screenshot) {
                document.getElementById('screenshotImg').src = "data:image/png;base64," + data.screenshot;
                screenshotBox.style.display = "block";
            }
        } catch(e) {
            emailStatus.innerText = "⚠️ Backend error. Try again."; emailStatus.style.color = "#ef4444";
        } finally {
            nextBtn.disabled = false; nextBtn.innerText = "Next & Check";
        }
    }

    function copyPart(){ navigator.clipboard.writeText(document.getElementById("emailPart").value); }
    function copyDomain(){ navigator.clipboard.writeText(document.getElementById("emailPart").value + "@outlook.com"); }
    function copyPass(){ navigator.clipboard.writeText("naruto@9156"); }
    function randomName(){
        document.getElementById("firstName").value = firstNames[Math.floor(Math.random()*firstNames.length)];
        document.getElementById("lastName").value = lastNames[Math.floor(Math.random()*lastNames.length)];
    }
    function copyFirst(){ navigator.clipboard.writeText(document.getElementById("firstName").value); }
    function copyLast(){ navigator.clipboard.writeText(document.getElementById("lastName").value); }
    function copyFull(){ navigator.clipboard.writeText(document.getElementById("firstName").value + " " + document.getElementById("lastName").value); }
    
    async function pasteApi() {
        try {
            const text = await navigator.clipboard.readText();
            document.getElementById("api").value = text;
        } catch (err) { alert("Clipboard access denied."); }
    }
    
    function downloadTxt(){
        let emailPart = document.getElementById("emailPart").value.trim();
        let api = document.getElementById("api").value.trim();
        let first = document.getElementById("firstName").value.trim();
        let last = document.getElementById("lastName").value.trim();
        if(!emailPart || !api) return alert("Email ya API missing hai!");
        let email = emailPart + "@outlook.com";
        let content = `Email: ${email}\\nUsername: ${emailPart}\\nFirst Name: ${first}\\nLast Name: ${last}\\nFull Name: ${first} ${last}\\nPassword: naruto@9156\\nAPI: ${api}`;
        let blob = new Blob([content], {type: "text/plain"});
        let a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = email + ".txt";
        document.body.appendChild(a); a.click(); document.body.removeChild(a);
    }

    randomName();
</script>
</body>
</html>"""

@app.get("/", response_class=HTMLResponse)
async def index():
    return HTML_CONTENT

@app.get("/api/fetch-otp")
async def fetch_otp():
    try:
        gmail_address = os.getenv("GMAIL_ADDRESS")
        app_password = os.getenv("APP_PASSWORD", "").replace(" ", "")
        
        if not gmail_address or not app_password:
            return JSONResponse({"status": "error", "message": "Env variables missing."})

        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(gmail_address, app_password)
        mail.select("inbox")

        status, messages = mail.search(None, '(FROM "microsoft")')
        if status != 'OK' or not messages[0]:
            return JSONResponse({"status": "error", "message": "No Microsoft emails found."})

        email_ids = messages[0].split()
        latest_ids = email_ids[-10:][::-1]

        found_otp = None
        found_email_id = None

        for e_id in latest_ids:
            status, data = mail.fetch(e_id, '(RFC822)')
            raw_email = data[0][1]
            msg = email.message_from_bytes(raw_email)
            
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() in ["text/plain", "text/html"]:
                        payload = part.get_payload(decode=True)
                        if payload: body += payload.decode(errors='ignore')
            else:
                payload = msg.get_payload(decode=True)
                if payload: body = payload.decode(errors='ignore')

            match = re.search(r'(?:Security code|verification code|code is|code:?)[^0-9]{0,20}(\d{6})', body, re.IGNORECASE)
            if not match:
                match = re.search(r'\b(\d{6})\b', body)
                
            if match:
                found_otp = match.group(1)
                found_email_id = e_id
                break 

        if found_otp:
            mail.store(found_email_id, '+FLAGS', '\\Seen')
            mail.logout()
            return JSONResponse({"status": "success", "otp": found_otp})
        else:
            mail.logout()
            return JSONResponse({"status": "error", "message": "Microsoft ke latest 10 emails me koi OTP nahi mila."})
            
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)})

@app.get("/api/check-outlook")
async def check_outlook(email_prefix: str):
    full_email = f"{email_prefix}@outlook.com"
    
    async with browser_lock:
        async with async_playwright() as p:
            browser = None
            try:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                
                await page.goto("https://signup.live.com/signup", timeout=40000)
                await page.wait_for_timeout(2000)
                
                email_input = page.locator('input[type="email"]')
                await email_input.wait_for(state="visible", timeout=15000)
                await email_input.fill(full_email)
                
                await page.click('button[type="submit"], input[type="submit"]')
                await page.wait_for_timeout(5000)
                
                screenshot_bytes = await page.screenshot()
                screenshot_b64 = base64.b64encode(screenshot_bytes).decode('utf-8')
                
                page_content = await page.content()
                page_text_lower = page_content.lower()
                
                if "username is already taken" in page_text_lower or "already a microsoft account" in page_text_lower or "someone already has this email" in page_text_lower or "this email is already" in page_text_lower:
                    return JSONResponse({"status": "success", "available": False, "screenshot": screenshot_b64})
                
                if await page.locator('input[type="password"]').count() > 0 or "create a password" in page_text_lower:
                    return JSONResponse({"status": "success", "available": True, "screenshot": screenshot_b64})
                    
                if "captcha" in page_text_lower or "funcaptcha" in page_text_lower or "prove you are human" in page_text_lower or await page.locator('iframe[title*="challenge"]').count() > 0:
                    return JSONResponse({"status": "error", "message": "Microsoft ne Captcha maang liya.", "screenshot": screenshot_b64})
                    
                return JSONResponse({"status": "error", "message": "Page ka status pata nahi chala, screenshot check karein.", "screenshot": screenshot_b64})
                
            except Exception as e:
                return JSONResponse({"status": "error", "message": str(e)})
            finally:
                if browser:
                    await browser.close()