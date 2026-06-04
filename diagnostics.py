from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from ...database import get_db
from ...schemas.diagnostic import DiagnosticSessionCreate, DiagnosticSessionResponse
from ...models.diagnostic import DiagnosticSession
from ...models.store import Store
from ...models.user import User
from ...api.deps import get_current_user
from ...core.multi_os_diagnostics import get_diagnostic_engine
from ...core.platform_detection import detect_platform

router = APIRouter()

@router.post("", response_model=DiagnosticSessionResponse, status_code=status.HTTP_201_CREATED)
def create_diagnostic_session(
    session_data: DiagnosticSessionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verify store belongs to user
    store = db.query(Store).filter(
        Store.id == session_data.store_id,
        Store.owner_id == current_user.id
    ).first()
    
    if not store:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Store not found"
        )
    
    new_session = DiagnosticSession(
        store_id=session_data.store_id,
        status="pending"
    )
    
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    
    return new_session

@router.get("/{session_id}", response_model=DiagnosticSessionResponse)
def get_diagnostic_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    session = db.query(DiagnosticSession).join(Store).filter(
        DiagnosticSession.id == session_id,
        Store.owner_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Diagnostic session not found"
        )
    
    return session

@router.get("", response_model=List[DiagnosticSessionResponse])
def list_diagnostic_sessions(
    store_id: int = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(DiagnosticSession).join(Store).filter(
        Store.owner_id == current_user.id
    )
    
    if store_id:
        query = query.filter(DiagnosticSession.store_id == store_id)
    
    sessions = query.all()
    return sessions

# Multi-OS Diagnostic Endpoints

@router.get("/multi-os/detect-platform")
def detect_current_platform():
    """Detect the current platform and version"""
    platform = detect_platform()
    return {"platform": platform}


@router.get("/multi-os/available-categories")
def get_available_diagnostic_categories(platform: Optional[str] = None):
    """Get available diagnostic categories for a platform"""
    engine = get_diagnostic_engine()
    if platform is None:
        platform = engine.platform or detect_platform()
    
    categories = engine.get_available_categories(platform)
    return {
        "platform": platform,
        "categories": categories,
        "count": len(categories)
    }


@router.get("/multi-os/rules-summary")
def get_diagnostic_rules_summary():
    """Get summary of diagnostic rules by platform"""
    engine = get_diagnostic_engine()
    rule_counts = engine.get_rule_count_by_platform()
    
    return {
        "platforms": rule_counts,
        "total_platforms": len(rule_counts),
        "total_rules": sum(rule_counts.values())
    }


@router.post("/multi-os/run")
def run_multi_os_diagnostics(
    platform: Optional[str] = None,
    category: Optional[str] = None,
    store_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Run multi-OS diagnostics for the current or specified platform"""
    try:
        engine = get_diagnostic_engine()
        
        # Auto-detect platform if not specified
        if platform is None:
            platform = detect_platform()
        
        # Run diagnostics
        results = engine.run_diagnostics(platform, category)
        
        # If store_id provided, create a diagnostic session
        if store_id:
            store = db.query(Store).filter(
                Store.id == store_id,
                Store.owner_id == current_user.id
            ).first()
            
            if not store:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Store not found"
                )
            
            # Create session record
            session = DiagnosticSession(
                store_id=store_id,
                status="completed",
                overall_score=results['summary']['overall_score']
            )
            db.add(session)
            db.commit()
            db.refresh(session)
            
            results['session_id'] = session.id
        
        return results
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Diagnostic execution failed: {str(e)}"
        )


@router.get("/multi-os/status/{platform}")
def get_platform_diagnostic_status(platform: str):
    """Get diagnostic capability status for a specific platform"""
    engine = get_diagnostic_engine()
    
    if platform not in engine.loaded_rules:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No diagnostics available for platform: {platform}"
        )
    
    rules = engine.loaded_rules[platform]
    categories = set(r.category for r in rules)
    
    return {
        "platform": platform,
        "total_rules": len(rules),
        "categories": sorted(list(categories)),
        "status": "available"
    }