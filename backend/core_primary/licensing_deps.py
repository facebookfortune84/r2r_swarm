from fastapi import Depends, HTTPException, status
from backend.core_primary.dependencies import get_current_user
from backend.shared.auth.models import User, LicenseStatus
from backend.shared.licensing.service import license_service
import datetime

async def check_license(current_user: User = Depends(get_current_user)):
    """Dependency to check if a user has an active and valid license."""
    lic = license_service.get_user_license(current_user.id)
    
    if not lic:
        # Default Trial or error?
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="No active license found. Please subscribe to a plan."
        )
    
    if lic.status != LicenseStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=f"License status: {lic.status}. Please update your payment information."
        )
        
    if lic.valid_to and lic.valid_to < datetime.datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="Your license has expired. Please renew."
        )
        
    # Example: Check if daily task limit is reached
    if not license_service.check_limit(current_user.id, "max_daily_tasks"):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Daily task limit reached for your plan."
        )
        
    return lic
