from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Text
from datetime import datetime
from app.db.session import Base

class Notification(Base):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True, index=True)
    title = Column(String(200), nullable=False)
    message = Column(Text)
    type = Column(String(50), default="info")  # info, warning, exchange, consent, document
    is_read = Column(Boolean, default=False)
    link = Column(String(255))
    created_at = Column(DateTime, default=lambda: datetime.utcnow())
