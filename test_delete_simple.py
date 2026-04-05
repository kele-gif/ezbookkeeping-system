#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')

from crud_operations import EzBookkeepingCRUD

api = EzBookkeepingCRUD(
    base_url="http://localhost:18080",
    token="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyVG9rZW5JZCI6IjM0NTc1NjI0Mzg2NzI2MzA1MDMiLCJqdGkiOiIzODEyMzg2MzMxOTc2MjY5ODI0IiwidXNlcm5hbWUiOiJhZG1pbiIsInR5cGUiOjgsImlhdCI6MTc3NTI5MTg0OSwiZXhwIjoxODA2ODI3ODQ5fQ.MV0gPlKpY-9eSBX2pEDc-5eXvRcmllrdYN_Qq2Nltv8"
)

print("Querying transactions...")
transactions = api.list_transactions(page=1, count=10)

if transactions:
    print(f"\nFound {len(transactions)} transactions, deleting...\n")
    
    for i, trans in enumerate(transactions, 1):
        tid = trans['id']
        comment = trans.get('comment', '')
        print(f"[{i}] Deleting: {tid} - {comment}")
        result = api.delete_transaction(tid)
        if result:
            print(f"    [OK] Deleted\n")
        else:
            print(f"    [FAIL] Failed\n")
else:
    print("\n[OK] No transactions found")

print("\nVerifying deletion...")
remaining = api.list_transactions(page=1, count=10)
if not remaining:
    print("[SUCCESS] All transactions deleted!")
else:
    print(f"[WARNING] {len(remaining)} transactions remain")
