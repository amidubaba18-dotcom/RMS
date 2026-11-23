from core.database import SessionLocal
from core.document_service import DocumentService

def test_registration():
    session = SessionLocal()
    
    print("--- Registering Document 1 ---")
    doc_data = {
        'direction': 'incoming',
        'title': 'Request for Annual Audit',
        'sender': 'Audit Service Ghana',
        'document_type_id': 1,      # Letter
        'classification_id': 1,     # Subject File
        'department_id': 3,         # Records Section
        'responsible_officer_id': 2 # Baba Records
    }
    
    # Current user is 2 (Records Officer)
    doc1, error = DocumentService.register_document(session, doc_data, current_user_id=2)
    
    if doc1:
        print(f"✅ Success! Registered: {doc1.reference_number}")
    else:
        print(f"❌ Error: {error}")

    print("\n--- Registering Document 2 ---")
    doc_data['title'] = 'Staff Promotion List'
    doc_data['direction'] = 'incoming'
    
    doc2, error = DocumentService.register_document(session, doc_data, current_user_id=2)
    
    if doc2:
        print(f"✅ Success! Registered: {doc2.reference_number}")
    else:
        print(f"❌ Error: {error}")
        
    session.close()

if __name__ == "__main__":
    test_registration()