from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import LeaveRequest, LeaveStatus
from ..schemas import LeaveRequestCreate, LeaveRequestResponse, LeaveRequestUpdate
from ..auth import verify_token

router = APIRouter(prefix="/leaves", tags=["leaves"])

@router.post("/", response_model=LeaveRequestResponse)
def request_leave(leave: LeaveRequestCreate, token_data: dict = Depends(verify_token), db: Session = Depends(get_db)):
    new_leave = LeaveRequest(
        employee_id=int(token_data["user_id"]),
        **leave.model_dump()
    )
    db.add(new_leave)
    db.commit()
    db.refresh(new_leave)
    return new_leave

@router.patch("/{leave_id}", response_model=LeaveRequestResponse)
def update_leave_status(leave_id: int, update: LeaveRequestUpdate, db: Session = Depends(get_db)):
    leave = db.query(LeaveRequest).filter(LeaveRequest.id == leave_id).first()
    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")
    
    if leave.status != LeaveStatus.PENDING:
        raise HTTPException(status_code=400, detail="Cannot update processed leave request")

    leave.status = update.status
    db.commit()
    db.refresh(leave)
    return leave

@router.get("/", response_model=list[LeaveRequestResponse])
def get_my_leaves(token_data: dict = Depends(verify_token), db: Session = Depends(get_db)):
    return db.query(LeaveRequest).filter(LeaveRequest.employee_id == int(token_data["user_id"])).all()