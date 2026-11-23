from sqlalchemy.orm import Session
from core.models import Document, DocumentMovement
from datetime import datetime

class DocumentService:
    @staticmethod
    def generate_reference_number(session: Session, direction: str, doc_type_id: int):
        """
        Generates a safe, unique reference number.
        Uses a database lock to prevent duplicate numbers if two users save at the same time.
        """
        # In a real system, you'd look up a 'settings' table for prefixes.
        # For now, we'll hardcode a simple format: DIR/TYPE/YYYY/00001
        year = datetime.now().year
        prefix = "IN" if direction == "incoming" else "OUT"
        
        # 1. Find the highest ID currently in the database
        # The .with_for_update() is the magic part! It locks the table row.
        last_doc = session.query(Document).order_by(Document.id.desc()).with_for_update().first()
        
        if last_doc:
            # Extract the sequence number (e.g., '00001' -> 1)
            last_seq = int(last_doc.reference_number.split('/')[-1])
            new_seq = last_seq + 1
        else:
            new_seq = 1
            
        # Format it to 5 digits (e.g., 00001)
        formatted_seq = str(new_seq).zfill(5)
        
        # Example result: IN/1/2026/00001 (We'll make this smarter later)
        ref_num = f"{prefix}/{doc_type_id}/{year}/{formatted_seq}"
        return ref_num

    @staticmethod
    def register_document(session: Session, data: dict, current_user_id: int):
        """
        Registers a new document and logs its initial movement.
        Returns (document, error_message).
        """
        try:
            # 1. Generate the safe reference number
            ref_num = DocumentService.generate_reference_number(
                session, data['direction'], data['document_type_id']
            )
            
            # 2. Create the document record
            new_doc = Document(
                reference_number=ref_num,
                direction=data['direction'],
                title=data['title'],
                sender=data.get('sender'),
                recipient=data.get('recipient'),
                document_type_id=data['document_type_id'],
                classification_id=data['classification_id'],
                department_id=data['department_id'],
                responsible_officer_id=data.get('responsible_officer_id'),
                priority=data.get('priority', 'normal'),
                status='registered',
                created_by=current_user_id
            )
            
            session.add(new_doc)
            session.flush() # Flush sends the data to DB so new_doc.id is generated, but doesn't COMMIT yet.
            
            # 3. Log the initial movement (received into the system)
            movement = DocumentMovement(
                document_id=new_doc.id,
                from_department_id=None, # No one sent it, it came from outside
                to_department_id=new_doc.department_id,
                from_user_id=None,
                to_user_id=new_doc.responsible_officer_id,
                action_taken="Document Registered",
                remarks="Initial registration into the system"
            )
            session.add(movement)
            
            # 4. Commit the transaction (save everything permanently)
            session.commit()
            return new_doc, None
            
        except Exception as e:
            # If ANYTHING fails, rollback the whole thing. No half-saved documents!
            session.rollback()
            return None, str(e)