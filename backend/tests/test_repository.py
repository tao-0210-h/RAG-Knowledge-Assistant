import sys
import os
import asyncio

project_root = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, "backend"))

from backend.db.database import init_db, async_session
from backend.db.repository import DocumentRepository


async def test():
    await init_db()
    async with async_session() as db:
        doc = await DocumentRepository.create(db, "test_repo.txt", "Test Repo.txt", "txt", 1024)
        print(f"Created: id={doc.id}, status={doc.status}")

        result = await DocumentRepository.get_list(db, page=1, page_size=10)
        print(f"List: total={result['total']}, items={len(result['items'])}")

        result2 = await DocumentRepository.get_list(db, keyword="repo")
        print(f"Search by keyword: total={result2['total']}")

        result3 = await DocumentRepository.get_list(db, status="uploading")
        print(f"Search by status: total={result3['total']}")

        await DocumentRepository.update_failed(db, doc.id, "Test error message")
        refreshed = await DocumentRepository.get_by_id(db, doc.id)
        print(f"After failed: status={refreshed.status}, error={refreshed.error_message}")

        await DocumentRepository.delete_by_id(db, doc.id)
        print("Deleted OK")

        result4 = await DocumentRepository.get_list(db)
        print(f"After delete: total={result4['total']}")

    print("All repository tests passed!")


asyncio.run(test())