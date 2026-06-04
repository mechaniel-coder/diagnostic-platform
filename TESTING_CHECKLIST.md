# Diagnostic Platform - Testing Checklist

## 🔧 Environment Setup

- [ ] Python 3.8+ installed
- [ ] Node.js 16+ and npm installed
- [ ] Virtual environment created for backend
- [ ] Backend dependencies installed (`pip install -r requirements.txt`)
- [ ] Frontend dependencies installed (`npm install`)
- [ ] Environment variables configured

### Environment Files to Check:
- [ ] `backend/.env` exists
- [ ] `frontend/.env` exists

---

## 🗄️ Database

### Initialization
- [ ] Database file created at `backend/app.db`
- [ ] All tables created (users, stores, diagnostic_sessions, etc.)
- [ ] Can connect to database without errors

### Test Commands:
```bash
cd backend
python -c "from app.database import engine, Base; Base.metadata.create_all(bind=engine); print('Database initialized')"
```

**Expected Result:** "Database initialized" message, no errors

**Status:** ⬜ Not Tested | ✅ Passed | ❌ Failed

**Notes:**

---

## 🖥️ Backend API

### Server Startup
- [ ] FastAPI server starts without errors
- [ ] Server runs on http://localhost:8000
- [ ] No import errors in console
- [ ] Swagger docs accessible at http://localhost:8000/docs

### Test Commands:
```bash
cd backend
uvicorn app.main:app --reload
```

**Expected Result:** Server starts, shows "Application startup complete"

**Status:** ⬜ Not Tested | ✅ Passed | ❌ Failed

**Notes:**

---

### Health Check Endpoint
- [ ] GET http://localhost:8000/health returns 200
- [ ] Response contains `{"status": "healthy"}`

### Test Commands:
```bash
curl http://localhost:8000/health
```

**Expected Result:** `{"status":"healthy"}`

**Status:** ⬜ Not Tested | ✅ Passed | ❌ Failed

**Notes:**

---

### Authentication Endpoints

#### User Registration
- [ ] POST /api/auth/register accepts new users
- [ ] Returns user object with id
- [ ] Password is hashed (not stored in plain text)
- [ ] Duplicate email registration fails appropriately

### Test Commands:
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test123!","full_name":"Test User"}'
```

**Expected Result:** JSON with user details (id, email, full_name)

**Status:** ⬜ Not Tested | ✅ Passed | ❌ Failed

**Notes:**

---

#### User Login
- [ ] POST /api/auth/login returns access token
- [ ] Invalid credentials return 401
- [ ] Token is valid JWT format

### Test Commands:
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test123!"}'
```

**Expected Result:** `{"access_token":"...", "token_type":"bearer"}`

**Status:** ⬜ Not Tested | ✅ Passed | ❌ Failed

**Token (save for next tests):**

---

#### Get Current User
- [ ] GET /api/auth/me returns user details
- [ ] Requires valid token
- [ ] Returns 401 without token

### Test Commands:
```bash
# Replace YOUR_TOKEN with the token from login
curl http://localhost:8000/api/auth/me \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Expected Result:** User object with email, full_name

**Status:** ⬜ Not Tested | ✅ Passed | ❌ Failed

**Notes:**

---

### Store Endpoints

#### Create Store
- [ ] POST /api/stores creates new store
- [ ] Requires authentication
- [ ] Returns store object

### Test Commands:
```bash
curl -X POST http://localhost:8000/api/stores \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Test Store","platform":"shopify","store_url":"https://test.myshopify.com"}'
```

**Expected Result:** Store object with id

**Status:** ⬜ Not Tested | ✅ Passed | ❌ Failed

**Store ID (save for next tests):**

---

#### List Stores
- [ ] GET /api/stores returns list of stores
- [ ] Only returns current user's stores
- [ ] Works with empty list

### Test Commands:
```bash
curl http://localhost:8000/api/stores \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Expected Result:** Array of store objects

**Status:** ⬜ Not Tested | ✅ Passed | ❌ Failed

**Notes:**

---

#### Get Single Store
- [ ] GET /api/stores/{id} returns store details
- [ ] Returns 404 for non-existent store
- [ ] Returns 403 for other user's store

### Test Commands:
```bash
curl http://localhost:8000/api/stores/STORE_ID \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Expected Result:** Store object

**Status:** ⬜ Not Tested | ✅ Passed | ❌ Failed

**Notes:**

---

### Diagnostic Endpoints

#### Create Diagnostic Session
- [ ] POST /api/diagnostics creates session
- [ ] Links to store correctly
- [ ] Initial status is correct

### Test Commands:
```bash
curl -X POST http://localhost:8000/api/diagnostics \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"store_id":STORE_ID}'
```

**Expected Result:** Session object with id and status

**Status:** ⬜ Not Tested | ✅ Passed | ❌ Failed

**Session ID (save for next tests):**

---

#### Get Diagnostic Session
- [ ] GET /api/diagnostics/{id} returns session
- [ ] Includes related test results
- [ ] Shows correct status

### Test Commands:
```bash
curl http://localhost:8000/api/diagnostics/SESSION_ID \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Expected Result:** Session object with details

**Status:** ⬜ Not Tested | ✅ Passed | ❌ Failed

**Notes:**

---

## 🎨 Frontend

### Development Server
- [ ] Frontend dev server starts
- [ ] Runs on http://localhost:5173
- [ ] No compilation errors
- [ ] Hot reload works

### Test Commands:
```bash
cd frontend
npm run dev
```

**Expected Result:** Server starts, "Local: http://localhost:5173/"

**Status:** ⬜ Not Tested | ✅ Passed | ❌ Failed

**Notes:**

---

### Page Access
- [ ] Home page loads (/)
- [ ] Login page loads (/login)
- [ ] Register page loads (/register)
- [ ] Dashboard loads after login (/dashboard)
- [ ] Stores page loads (/stores)
- [ ] No console errors on page load

**Status:** ⬜ Not Tested | ✅ Passed | ❌ Failed

**Console Errors (if any):**

---

### User Interface Tests

#### Registration Flow
- [ ] Registration form displays
- [ ] Can enter email, password, name
- [ ] Form validation works
- [ ] Submit button enabled when form valid
- [ ] Error messages display for invalid input
- [ ] Success redirects to login or dashboard

**Status:** ⬜ Not Tested | ✅ Passed | ❌ Failed

**Notes:**

---

#### Login Flow
- [ ] Login form displays
- [ ] Can enter credentials
- [ ] Remember me checkbox works
- [ ] Successful login redirects to dashboard
- [ ] Failed login shows error message
- [ ] Token is stored (check localStorage/sessionStorage)

**Status:** ⬜ Not Tested | ✅ Passed | ❌ Failed

**Notes:**

---

#### Dashboard
- [ ] Dashboard loads after login
- [ ] Shows user information
- [ ] Displays store count or list
- [ ] Navigation works
- [ ] Logout button works

**Status:** ⬜ Not Tested | ✅ Passed | ❌ Failed

**Notes:**

---

#### Store Management
- [ ] Can view stores list
- [ ] Can create new store
- [ ] Store form validates input
- [ ] Can view store details
- [ ] Can edit store (if implemented)
- [ ] Can delete store (if implemented)

**Status:** ⬜ Not Tested | ✅ Passed | ❌ Failed

**Notes:**

---

#### Diagnostic Tests
- [ ] Can start diagnostic from store page
- [ ] Progress indicator shows
- [ ] Test results display
- [ ] Can view detailed results
- [ ] Can download report (if implemented)
- [ ] Can email report (if implemented)

**Status:** ⬜ Not Tested | ✅ Passed | ❌ Failed

**Notes:**

---

## 🔌 Integration Tests

### Frontend-Backend Connection
- [ ] Frontend can reach backend API
- [ ] CORS allows requests from frontend
- [ ] API base URL configured correctly
- [ ] Authentication tokens pass correctly
- [ ] Error responses handled properly

**Status:** ⬜ Not Tested | ✅ Passed | ❌ Failed

**Notes:**

---

### Data Flow
- [ ] User registration → Creates DB record → Returns to frontend
- [ ] User login → Validates → Returns token → Stored in frontend
- [ ] Create store → Saves to DB → Displays in UI
- [ ] Start diagnostic → Creates session → Updates in real-time

**Status:** ⬜ Not Tested | ✅ Passed | ❌ Failed

**Notes:**

---

## 🐛 Common Issues to Check

### Backend Issues
- [ ] Port 8000 already in use
- [ ] Database connection errors
- [ ] Missing dependencies
- [ ] Import errors
- [ ] JWT secret key not set

**Issues Found:**

---

### Frontend Issues
- [ ] Port 5173 already in use
- [ ] API calls returning CORS errors
- [ ] Environment variables not loaded
- [ ] Build errors in console
- [ ] TypeScript errors

**Issues Found:**

---

### Network Issues
- [ ] Backend not reachable from frontend
- [ ] Wrong API base URL
- [ ] Firewall blocking requests
- [ ] Proxy configuration needed

**Issues Found:**

---

## 📊 Summary

### Working Components
List what's confirmed working:
1.
2.
3.

### Broken Components
List what's not working:
1.
2.
3.

### Missing Features
List what needs to be built:
1.
2.
3.

### Priority Fixes
What should be fixed first:
1.
2.
3.

---

## Next Steps

Based on test results:
- [ ] Fix critical backend issues
- [ ] Fix critical frontend issues
- [ ] Complete missing integrations
- [ ] Implement missing features
- [ ] Add proper error handling
- [ ] Write automated tests
