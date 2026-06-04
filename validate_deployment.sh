#!/bin/bash

# Diagnostic Platform - Deployment Validation Script
# Verifies that all components are properly deployed and working

set -e

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
ORANGE='\033[0;33m'
NC='\033[0m'

# Configuration
DOMAIN="420andgames.shop"
API_URL="https://$DOMAIN/api"
TIMEOUT=10
PASSED=0
FAILED=0
WARNINGS=0

# Helper functions
print_header() {
    echo ""
    echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
}

print_test() {
    echo -e "${BLUE}[TEST]${NC} $1..."
}

print_pass() {
    echo -e "${GREEN}[✓]${NC} $1"
    ((PASSED++))
}

print_fail() {
    echo -e "${RED}[✗]${NC} $1"
    ((FAILED++))
}

print_warn() {
    echo -e "${ORANGE}[⚠]${NC} $1"
    ((WARNINGS++))
}

# Main validation
print_header "Diagnostic Platform - Deployment Validation"
echo -e "Domain: ${YELLOW}$DOMAIN${NC}"
echo -e "API URL: ${YELLOW}$API_URL${NC}"
echo ""

# === SECTION 1: Basic Connectivity ===
print_header "1. BASIC CONNECTIVITY TESTS"

print_test "DNS Resolution"
if ping -c 1 -W $TIMEOUT "$DOMAIN" > /dev/null 2>&1; then
    print_pass "DNS resolution successful"
else
    print_fail "DNS resolution failed"
fi

print_test "HTTPS Connectivity"
if curl -k --max-time $TIMEOUT "$DOMAIN" > /dev/null 2>&1; then
    print_pass "HTTPS connection successful"
else
    print_fail "HTTPS connection failed"
fi

# === SECTION 2: SSL Certificate ===
print_header "2. SSL CERTIFICATE VALIDATION"

print_test "SSL Certificate Validity"
CERT_INFO=$(openssl s_client -connect "$DOMAIN:443" -showcerts < /dev/null 2>/dev/null)
EXPIRY=$(echo | openssl s_client -servername "$DOMAIN" -connect "$DOMAIN:443" 2>/dev/null | openssl x509 -noout -enddate)
if [ ! -z "$EXPIRY" ]; then
    print_pass "SSL Certificate found: $EXPIRY"
else
    print_fail "SSL Certificate validation failed"
fi

# === SECTION 3: API Health ===
print_header "3. API HEALTH CHECKS"

print_test "API Health Endpoint"
HEALTH_RESPONSE=$(curl -k --max-time $TIMEOUT "$API_URL/health" 2>/dev/null)
if echo "$HEALTH_RESPONSE" | grep -q "healthy\|ok\|status"; then
    print_pass "API Health: $HEALTH_RESPONSE"
else
    print_fail "API Health check failed or no response"
fi

print_test "API Response Headers"
HEADERS=$(curl -k -s -I --max-time $TIMEOUT "$API_URL/health" 2>/dev/null | grep -i "content-type\|server\|x-powered")
if [ ! -z "$HEADERS" ]; then
    print_pass "API Headers detected"
    echo "$HEADERS" | sed 's/^/  /'
else
    print_warn "Unable to detect API headers"
fi

# === SECTION 4: Application Endpoints ===
print_header "4. APPLICATION ENDPOINT VALIDATION"

ENDPOINTS=(
    "GET:$API_URL/health:health endpoint"
    "GET:$API_URL/enterprise/clients:clients list"
    "GET:$API_URL/enterprise/reports:reports engine"
    "GET:$API_URL/enterprise/assets:asset manager"
)

for endpoint in "${ENDPOINTS[@]}"; do
    IFS=':' read -r METHOD URL DESC <<< "$endpoint"
    print_test "Testing $DESC"
    
    RESPONSE=$(curl -k -s -w "\n%{http_code}" --max-time $TIMEOUT -X "$METHOD" "$URL" 2>/dev/null)
    HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
    
    if [[ "$HTTP_CODE" == "200" ]] || [[ "$HTTP_CODE" == "401" ]] || [[ "$HTTP_CODE" == "403" ]]; then
        print_pass "$DESC ($HTTP_CODE)"
    elif [[ "$HTTP_CODE" == "404" ]]; then
        print_warn "$DESC not found - may not be initialized ($HTTP_CODE)"
    else
        print_fail "$DESC failed ($HTTP_CODE)"
    fi
done

# === SECTION 5: Database ===
print_header "5. DATABASE CONNECTIVITY"

print_test "Database Connection"
if command -v psql &> /dev/null; then
    if psql -h localhost -U "$DB_USER" -d "$DB_NAME" -c "SELECT 1;" > /dev/null 2>&1; then
        print_pass "PostgreSQL connection successful"
    else
        print_warn "PostgreSQL connection test failed - may need SSH access"
    fi
else
    print_warn "psql not found - cannot test database locally"
fi

# === SECTION 6: Frontend ===
print_header "6. FRONTEND VALIDATION"

print_test "Frontend Loading (Root)"
FRONTEND_RESPONSE=$(curl -k -s --max-time $TIMEOUT "https://$DOMAIN/" | head -c 200)
if echo "$FRONTEND_RESPONSE" | grep -qE "<html|<!DOCTYPE"; then
    print_pass "Frontend HTML detected"
else
    print_warn "Frontend may not be deployed yet"
fi

print_test "Static Assets"
CSS_RESPONSE=$(curl -k -s -w "%{http_code}" --max-time $TIMEOUT "https://$DOMAIN/style.css" 2>/dev/null)
JS_RESPONSE=$(curl -k -s -w "%{http_code}" --max-time $TIMEOUT "https://$DOMAIN/app.js" 2>/dev/null)

if [[ "$CSS_RESPONSE" != "404" ]] || [[ "$JS_RESPONSE" != "404" ]]; then
    print_pass "Static assets found"
else
    print_warn "Static assets not found - may need frontend deployment"
fi

# === SECTION 7: Performance ===
print_header "7. PERFORMANCE METRICS"

print_test "Response Time - Health"
START=$(date +%s%N)
curl -k -s --max-time $TIMEOUT "$API_URL/health" > /dev/null 2>&1
END=$(date +%s%N)
RESPONSE_TIME=$(( (END - START) / 1000000 ))
if [ "$RESPONSE_TIME" -lt 5000 ]; then
    print_pass "Health endpoint: ${RESPONSE_TIME}ms"
else
    print_warn "Health endpoint slow: ${RESPONSE_TIME}ms"
fi

print_test "Response Time - Frontend"
START=$(date +%s%N)
curl -k -s --max-time $TIMEOUT "https://$DOMAIN/" > /dev/null 2>&1
END=$(date +%s%N)
RESPONSE_TIME=$(( (END - START) / 1000000 ))
if [ "$RESPONSE_TIME" -lt 5000 ]; then
    print_pass "Frontend: ${RESPONSE_TIME}ms"
else
    print_warn "Frontend slow: ${RESPONSE_TIME}ms"
fi

# === SECTION 8: Security Headers ===
print_header "8. SECURITY HEADERS VALIDATION"

HEADERS=$(curl -k -s -I --max-time $TIMEOUT "https://$DOMAIN/" 2>/dev/null)

SECURITY_HEADERS=(
    "Strict-Transport-Security"
    "X-Content-Type-Options"
    "X-Frame-Options"
    "X-XSS-Protection"
    "Content-Security-Policy"
)

for header in "${SECURITY_HEADERS[@]}"; do
    print_test "Security Header: $header"
    if echo "$HEADERS" | grep -iq "$header"; then
        print_pass "Header found: $header"
    else
        print_warn "Header missing: $header"
    fi
done

# === SECTION 9: Compression ===
print_header "9. COMPRESSION VALIDATION"

print_test "Gzip Compression"
ENCODING=$(curl -k -s -I --max-time $TIMEOUT -H "Accept-Encoding: gzip" "https://$DOMAIN/" 2>/dev/null | grep -i "Content-Encoding")
if echo "$ENCODING" | grep -iq "gzip"; then
    print_pass "Gzip compression enabled"
else
    print_warn "Gzip compression may not be enabled"
fi

# === SECTION 10: Caching ===
print_header "10. CACHING VALIDATION"

print_test "Cache Headers"
CACHE=$(curl -k -s -I --max-time $TIMEOUT "https://$DOMAIN/" 2>/dev/null | grep -i "Cache-Control")
if [ ! -z "$CACHE" ]; then
    print_pass "Cache headers found: $CACHE"
else
    print_warn "Cache headers not detected"
fi

# === SECTION 11: Directory Structure ===
print_header "11. APPLICATION DIRECTORY STRUCTURE"

DIRECTORIES=(
    "backend"
    "logs"
    "uploads"
    "config"
)

for dir in "${DIRECTORIES[@]}"; do
    APP_DIR="$HOME/public_html/diagnostic-platform"
    if [ -d "$APP_DIR/$dir" ]; then
        print_pass "Directory exists: $dir"
    else
        print_warn "Directory missing: $dir"
    fi
done

# === SECTION 12: Process Status ===
print_header "12. PROCESS STATUS"

print_test "Gunicorn Process"
if pgrep -f "gunicorn" > /dev/null; then
    WORKERS=$(pgrep -f "gunicorn" | wc -l)
    print_pass "Gunicorn running ($WORKERS processes)"
else
    print_warn "Gunicorn process not found"
fi

print_test "Python Process"
if pgrep -f "python" > /dev/null; then
    INSTANCES=$(pgrep -f "python" | wc -l)
    print_pass "Python running ($INSTANCES instances)"
else
    print_warn "Python process not found"
fi

# === SECTION 13: File Permissions ===
print_header "13. FILE PERMISSIONS"

APP_DIR="$HOME/public_html/diagnostic-platform"
print_test "App Directory Permissions"
if [ -d "$APP_DIR" ]; then
    PERMS=$(stat -c "%A" "$APP_DIR")
    print_pass "App directory permissions: $PERMS"
else
    print_warn "App directory not accessible"
fi

print_test ".env File Security"
if [ -f "$APP_DIR/.env" ]; then
    ENV_PERMS=$(stat -c "%a" "$APP_DIR/.env")
    if [ "$ENV_PERMS" == "600" ] || [ "$ENV_PERMS" == "400" ]; then
        print_pass ".env properly secured ($ENV_PERMS)"
    else
        print_warn ".env may not be secure ($ENV_PERMS) - should be 600"
    fi
fi

# === SUMMARY ===
print_header "VALIDATION SUMMARY"

TOTAL=$((PASSED + FAILED + WARNINGS))
PASS_RATE=$(( (PASSED * 100) / TOTAL ))

echo -e "${GREEN}Passed:${NC}   $PASSED"
echo -e "${RED}Failed:${NC}   $FAILED"
echo -e "${ORANGE}Warnings:${NC} $WARNINGS"
echo -e "Total:    $TOTAL"
echo ""
echo -e "Success Rate: ${PASS_RATE}%"
echo ""

# Recommendations
print_header "RECOMMENDATIONS"

if [ $FAILED -gt 0 ]; then
    echo -e "${RED}CRITICAL ISSUES FOUND:${NC}"
    echo "1. Review failed tests above"
    echo "2. Check logs: tail -f logs/app.log"
    echo "3. Verify .env configuration"
    echo "4. Ensure database is running"
    echo "5. Check web server configuration"
fi

if [ $WARNINGS -gt 0 ]; then
    echo -e "${ORANGE}WARNINGS DETECTED:${NC}"
    echo "1. Not all expected headers present"
    echo "2. Some endpoints not responding"
    echo "3. Consider enabling missing security headers"
    echo "4. Performance could be optimized"
fi

if [ $FAILED -eq 0 ] && [ $PASS_RATE -ge 80 ]; then
    echo -e "${GREEN}✓ DEPLOYMENT VALIDATION SUCCESSFUL${NC}"
    echo ""
    echo "Your diagnostic platform appears to be properly deployed!"
    echo ""
    echo "Next Steps:"
    echo "1. Monitor the application logs"
    echo "2. Test with real user data"
    echo "3. Setup automated monitoring"
    echo "4. Configure backup schedules"
    echo "5. Plan scaling strategy"
fi

echo ""
echo -e "${BLUE}For more details, check:${NC}"
echo "- Logs: $APP_DIR/logs/app.log"
echo "- Config: $APP_DIR/.env"
echo "- Guide: CPANEL_DEPLOYMENT_GUIDE.md"
echo "- Checklist: DEPLOYMENT_CHECKLIST.md"
echo ""
