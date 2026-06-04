# DiagnosticPlatform Licensing Tiers & Feature Matrix

**Last Updated**: February 9, 2026

## Overview

This document defines all 8 licensing tiers with comprehensive feature limits designed to maximize conversion while providing clear value at each level.

---

## Tier Comparison Matrix

| Feature | Trial 1D | Trial 3D | Premium User | Premium Tech | Business Trial | Business Admin | Business User | Business Tech |
|---------|:--------:|:--------:|:------------:|:------------:|:--------------:|:--------------:|:-------------:|:-------------:|
| **Duration** | 1 day | 3 days | 1 year | 1 year | 3 days | 1 year | 1 year | 1 year |
| **Max Activations** | 1 | 1 | 2 | 3 | 5 | Unlimited | 2 | 3 |
| **Max Devices** | 1 | 2 | 3 | 150 | 50 | Unlimited | 2 | 1,000 |
| **Diagnostic Rules** | 500 | 1,500 | 2,458 | 2,458 | 2,458 | 2,458 | 2,458 | 2,458 |
| **Concurrent Sessions** | 1 | 1 | 1 | 10 | 5 | 100 | 1 | 20 |
| **Remote Access** | ❌ | View Only | ❌ | ✅ Full | ✅ Full | ✅ Full | Receive Only | ✅ Full |
| **Remote Commands** | ❌ | ❌ | ❌ | ✅ All 10 | ✅ All 10 | ✅ All 10 | ❌ | ✅ All 10 |
| **Local Fixes** | ❌ | ✅ 2 cmds | ✅ 5 cmds | ✅ All | ✅ All | ✅ All | ✅ 3 cmds | ✅ All |
| **USB Transfer** | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| **API Access** | ❌ | ❌ | ❌ | Basic | Demo | Enterprise | ❌ | Standard |
| **Team Management** | ❌ | ❌ | ❌ | 3 members | 5 members | Unlimited | ❌ | ❌ |
| **Admin Console** | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ Full | ❌ | View Only |
| **Audit Logs** | ❌ | ❌ | ✅ Own | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Custom Branding** | ❌ | ❌ | ❌ | ✅ | ✅ | ✅ | Inherits | Inherits |
| **White Label** | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ | ❌ |
| **SSO (SAML/OAuth)** | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ | ✅ |
| **Priority Support** | ❌ | ❌ | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| **Phone Support** | ❌ | ❌ | ❌ | ✅ | ❌ | ✅ | ❌ | ✅ |

---

## Detailed Tier Specifications

### 1. **Trial 1 Day** (trial_1d)

**Target**: Quick evaluation - "See if this solves my problem"

#### Limits
- **Duration**: 1 day (strict expiry)
- **Activations**: 1 device only
- **Diagnostics**: 3 per day, 500 basic rules only
- **Devices**: 1

#### Capabilities
- ✅ View diagnostic results
- ✅ Export 1 report
- ❌ No fixes, no remote access
- ❌ Read-only mode

#### Commands Available
None (diagnostics only)

#### Conversion Strategy
- Show diagnostic value immediately
- Display "X issues found - upgrade to fix" message
- Offer 3-day trial extension

---

### 2. **Trial 3 Day** (trial_3d)

**Target**: Serious evaluation - "Test complete workflow"

#### Limits
- **Duration**: 3 days (strict expiry)
- **Activations**: 1 device
- **Diagnostics**: 10 per day, 1,500 standard rules
- **Devices**: 2

#### Capabilities
- ✅ Full diagnostics (1,500/2,458 rules)
- ✅ Local fixes (2 commands)
- ✅ USB export/import
- ✅ View remote sessions (no control)
- ✅ Export 5 reports

#### Commands Available
1. `clear_cache` - Basic cleanup
2. `restart_service` - Service recovery

#### Conversion Strategy
- Enable enough functionality to experience value
- Show "X advanced diagnostics locked" prompts
- Display remote access demo (view-only)
- "Upgrade to fix remotely" CTA

---

### 3. **Premium User** (premium_user)

**Target**: Individual consumers - "Fix my personal devices"

**Price Point**: $39-59/year

#### Limits
- **Duration**: 1 year
- **Activations**: 2 (home PC + laptop)
- **Diagnostics**: Unlimited, full 2,458 rules
- **Devices**: 3 managed devices

#### Capabilities
- ✅ Complete diagnostic suite
- ✅ Local repair automation
- ✅ USB backup/restore
- ✅ Personal history tracking
- ✅ 50 report exports/year
- ✅ Priority email support

#### Commands Available (5 total)
1. `clear_cache` - Cleanup
2. `restart_service` - Service management
3. `kill_process` - Process termination
4. `repair_file` - File repair
5. `update_driver` - Driver updates

#### Upsell Path
→ Premium Technician for remote support capability

---

### 4. **Premium Technician** (premium_technician)

**Target**: Freelance techs, small repair shops - "Support my clients remotely"

**Price Point**: $199-299/year

#### Limits
- **Duration**: 1 year
- **Activations**: 3 workstations
- **Diagnostics**: Unlimited, full suite + security scans
- **Devices**: 150 client devices
- **Sessions**: 10 concurrent

#### Capabilities
- ✅ Full remote control
- ✅ All 10 command types
- ✅ Offline USB diagnostics
- ✅ Session recording
- ✅ Team management (up to 3 members)
- ✅ Custom branding (logo/colors)
- ✅ Basic API access (rate limited: 1,000 calls/day)
- ✅ 500 report exports/year
- ✅ Priority + phone support

#### Commands Available
**All 10 commands**:
1. `clear_cache`
2. `restart_service`
3. `kill_process`
4. `run_command`
5. `download_file`
6. `repair_file`
7. `update_driver`
8. `modify_registry`
9. `install_software`
10. `uninstall_software`

#### Team Management
- Add 2 assistants/junior techs
- Role-based permissions
- Shared session history

#### Upsell Path
→ Business Admin for unlimited devices + white label

---

### 5. **Business Trial 3 Day** (business_trial_3d)

**Target**: IT decision makers - "Evaluate for our team"

#### Limits
- **Duration**: 3 days
- **Activations**: 5 team members
- **Diagnostics**: 100/day, full suite
- **Devices**: 50
- **Sessions**: 5 concurrent

#### Capabilities
- ✅ Full admin console access
- ✅ Team/role management
- ✅ All remote capabilities
- ✅ Demo API access (100 calls)
- ✅ Audit logging
- ✅ Custom branding preview
- ✅ 20 report exports

#### Commands Available
All 10 commands

#### Conversion Strategy
- Show full enterprise capability
- Provide usage analytics dashboard
- "X users active, Y issues resolved" metrics
- Schedule demo call on day 2

---

### 6. **Business Admin** (business_admin)

**Target**: IT managers, CIOs - "Manage our entire infrastructure"

**Price Point**: $2,999-4,999/year (per admin seat)

#### Limits
- **Duration**: 1 year
- **Activations**: Unlimited admin seats
- **Diagnostics**: Unlimited
- **Devices**: Unlimited
- **Sessions**: 100 concurrent

#### Capabilities
- ✅ Complete admin dashboard
- ✅ Unlimited user management
- ✅ Full RBAC (role-based access)
- ✅ SSO integration (SAML/OAuth)
- ✅ Enterprise API (unlimited)
- ✅ White label (remove all branding)
- ✅ Compliance reports (SOC2/HIPAA)
- ✅ 2-year data retention
- ✅ Dedicated support team
- ✅ On-premise deployment option
- ✅ Session recording + export
- ✅ Unlimited report exports

#### Commands Available
All 10 commands + custom script execution

#### Enterprise Features
- Multi-tenancy support
- Advanced scheduling (maintenance windows)
- Integration with ITSM tools (ServiceNow, Jira)
- Custom diagnostic rule creation
- SLA management
- Dedicated account manager

#### Typical Org Structure
- 3-5 admins
- 10-50 technicians
- 100-5,000 users

---

### 7. **Business User** (business_user)

**Target**: Employees - "Fix my work computer with IT guidance"

**Price Point**: $19-29/year per seat (volume pricing)

#### Limits
- **Duration**: 1 year
- **Activations**: 2 (work device + backup)
- **Diagnostics**: Unlimited, full suite
- **Devices**: 2 (own devices only)
- **Sessions**: 1 concurrent

#### Capabilities
- ✅ Full diagnostics on own device
- ✅ Limited local fixes (3 safe commands)
- ✅ Can request help from IT techs
- ✅ Receive remote assistance (controlled by tech)
- ✅ Activity logged for admin
- ✅ 10 report exports/year

#### Commands Available (3 safe commands)
1. `clear_cache` - Basic cleanup
2. `restart_service` - Service restart
3. `repair_file` - File repair

#### Special Features
- **Request Help Button**: One-click to notify IT
- **Receive Remote Assistance**: Tech can connect
- **Self-Service Portal**: View own device history
- **Inherits org branding**

#### Use Case
- Standard employee workstation
- Reduce help desk tickets
- Empower self-service with IT oversight

---

### 8. **Business Technician** (business_technician)

**Target**: IT support staff - "Support our employees remotely"

**Price Point**: $499-799/year per tech seat

#### Limits
- **Duration**: 1 year
- **Activations**: 3 workstations
- **Diagnostics**: Unlimited
- **Devices**: 1,000 endpoints
- **Sessions**: 20 concurrent

#### Capabilities
- ✅ Full remote support
- ✅ All 10 command types
- ✅ Offline field tech kit (USB)
- ✅ Session recording
- ✅ View all team sessions
- ✅ Limited admin console (view only)
- ✅ Standard API access (10,000 calls/day)
- ✅ Batch operations (fix multiple devices)
- ✅ Scheduled maintenance
- ✅ Ticket system integration
- ✅ 1,000 report exports/year
- ✅ Priority + phone support
- ✅ Uses org SSO

#### Commands Available
All 10 commands + batch execution

#### Workflow Integration
- ServiceNow connector
- Jira integration
- Slack notifications
- Email alerts
- Webhook automation

#### Permissions
- Can manage sessions (not users)
- Can execute all fixes
- Can view (not edit) org settings
- Can generate reports

#### Typical Assignment
- Tier 1/2 support staff
- Field technicians
- Help desk operators
- 10-20 techs per 500 employees

---

## Feature Flag Definitions

### Diagnostic Depth Levels

| Level | Rules | Description |
|-------|------:|-------------|
| **basic** | 500 | Core hardware/OS diagnostics only |
| **standard** | 1,500 | + Common software issues |
| **full** | 2,458 | All rules including advanced security |

### Remote Access Modes

| Mode | Capability |
|------|------------|
| **false** | No remote access |
| **view_only** | Can watch, can't control |
| **receive_only** | Can be helped by techs |
| **true** / **full** | Full remote control |

### API Access Tiers

| Tier | Rate Limit | Features |
|------|-----------|----------|
| **false** | None | No API access |
| **demo** | 100 calls | Testing only |
| **basic** | 1,000/day | Automation scripts |
| **standard** | 10,000/day | Integration workflows |
| **enterprise** | Unlimited | Full platform access |

### Admin Console Levels

| Level | Access |
|-------|--------|
| **false** | No admin access |
| **limited** / **view_only** | Read-only dashboard |
| **true** / **full** | Complete admin control |

---

## Pricing Strategy Recommendations

### Consumer Tiers

| Tier | Annual Price | Monthly Equiv | Target Audience |
|------|-------------:|-------------:|-----------------|
| Trial 1D | Free | - | Evaluation |
| Trial 3D | Free | - | Serious evaluation |
| Premium User | $49 | $4.08 | Home users |
| Premium Tech | $249 | $20.75 | Freelancers |

### Business Tiers

| Tier | Per Seat/Year | Volume Discount | Target |
|------|-------------:|----------------|--------|
| Business Trial | Free | - | Decision makers |
| Business Admin | $3,999 | 10+: 15% off | IT leadership |
| Business User | $24 | 50+: 30% off, 200+: 40% off | All employees |
| Business Tech | $599 | 5+: 10% off | Support staff |

### Volume Pricing Example

**Company with 500 employees:**
- 3 Admin seats: 3 × $3,999 = $11,997
- 10 Technician seats: 10 × $539 (10% off) = $5,390
- 400 User seats: 400 × $14.40 (40% off) = $5,760
- **Total: $23,147/year** (~$46/employee/year)

**Compare to TeamViewer**: 10 tech seats × $999 = $9,990 (no user licensing)
**Your Platform**: Better diagnostics + employee self-service for 2.3x cost

---

## Enforcement Points

### Where Feature Flags Are Checked

1. **Application Startup**
   - License validation
   - Feature loading based on plan
   - UI element visibility

2. **Diagnostic Engine**
   - Rule loading (basic/standard/full)
   - Daily diagnostic limit counter
   - Export capability check

3. **Remote Session Creation**
   - Remote access permission check
   - Concurrent session limit
   - Session recording flag

4. **Command Execution**
   - Command type whitelist validation
   - Batch operation permission
   - USB transfer capability

5. **API Endpoints**
   - Rate limiting by tier
   - Endpoint availability check
   - Authentication method (SSO required?)

6. **Admin Dashboard**
   - Console visibility
   - User management permissions
   - Audit log access

---

## Conversion Funnels

### Trial → Premium User

**Day 1 (Trial 1D)**:
- User runs diagnostic → Finds 8 issues
- 6 fixable with Premium
- CTA: "Upgrade for $49/year to fix all issues instantly"

**Day 3 (Trial 3D)**:
- User fixes 2 issues with allowed commands
- 6 issues remain (need Premium)
- CTA: "Unlock 3 more fix commands for $49/year"

**Conversion Rate Target**: 15-20%

### Premium Tech → Business Admin

**Trigger**: Premium tech reaches 150 device limit

**Upsell**: 
- "Managing more than 150 devices?"
- "Add team members for $599/seat"
- **or** "Upgrade to Business Admin for unlimited"

**Conversion Rate Target**: 10-15%

### Business User → Business Tech

**Trigger**: User requests help 5+ times/month

**Upsell**:
- "You're power user - consider tech role"
- "Unlock remote support for $50/month"

**Conversion Rate Target**: 5%

---

## Implementation Checklist

### Backend
- [x] License model supports all 8 plans
- [x] Feature flag definitions in `PLAN_DEFINITIONS`
- [ ] Middleware to enforce limits at runtime
- [ ] API rate limiting per tier
- [ ] Usage tracking (diagnostics/day, sessions, etc.)
- [ ] Expiry enforcement (1 day = strict 24 hours)

### Frontend
- [ ] License-aware UI rendering
- [ ] Feature gate components
- [ ] Upgrade prompts at limit touchpoints
- [ ] Tier comparison page
- [ ] In-app purchase flow

### Testing
- [ ] Generate test licenses for all 8 tiers
- [ ] Verify limit enforcement
- [ ] Test trial expiry (exactly 1 day / 3 days)
- [ ] Validate upgrade paths
- [ ] Check API rate limiting

---

## Next Steps

1. **Implement Feature Flag Middleware** in backend
   - Check license on every API call
   - Return 403 + upgrade message when limit hit

2. **Create Tier Comparison Page** in UI
   - Side-by-side grid
   - "Current Plan" highlight
   - "Upgrade" CTAs

3. **Build Usage Dashboard**
   - Show: X/Y diagnostics used today
   - "You're on Premium User - 3 devices, 1/3 used"

4. **Add Trial Expiry Countdown**
   - "2 days 14 hours remaining"
   - "Upgrade now to keep access"

5. **Implement Upgrade Flow**
   - Stripe integration
   - Instant license upgrade
   - No service interruption

---

## Questions for Further Definition

1. **Grace Period**: Should expired licenses get 1-3 days read-only access?
2. **Trials**: Can user run trial_1d then trial_3d, or one trial per email?
3. **Downgrades**: If Premium Tech → Premium User, what happens to 150 devices?
4. **Overage**: If business_tech hits 1,000 device limit, hard block or overage fee?
5. **Concurrency**: If 10 sessions active, does 11th queue or fail immediately?

---

**Document Version**: 1.0  
**Author**: GitHub Copilot  
**Generated**: February 9, 2026
