"""Database-free Interior draft store for current no-auth MCP tests."""
from __future__ import annotations
import copy
import engine
import store

class MemoryStore:
    def __init__(self):
        self.documents={}
        self.owner="test-user-a"
        self.counter=0
        self.history={}
        self.retry_keys={}

    def create(self, owner_id, data, compiled, title="", idempotency_key=None):
        if idempotency_key:
            key=(owner_id,idempotency_key)
            fingerprint=store._request_fingerprint(data)
            if key in self.retry_keys:
                existing,old_hash=self.retry_keys[key]
                if old_hash!=fingerprint:
                    raise engine.CloudError("IDEMPOTENCY_CONFLICT","Retry key conflicts with previous request")
                return self.get(existing)
        self.counter+=1
        key="imd_"+f"{self.counter:032x}"
        row={
            "handle":key,"owner_id":owner_id,"title":title,"data":copy.deepcopy(data),
            "layout":compiled["layout"],"solution":compiled["solution"],
            "validation":compiled["validation"],"version":1,
            "created_at":"2026-11-11T10:00:00+00:00",
            "expires_at":"2026-11-12T10:00:00+00:00",
        }
        self.documents[key]=row
        self.history[key]=[]
        if idempotency_key:
            self.retry_keys[(owner_id,idempotency_key)]=(key,fingerprint)
        return copy.deepcopy(row)

    def get(self,handle):
        if handle not in self.documents:
            raise engine.CloudError("DRAFT_NOT_FOUND","Design not found")
        return copy.deepcopy(self.documents[handle])

    def get_for_owner(self,handle,owner_id):
        row=self.get(handle)
        if row["owner_id"]!=owner_id:
            raise engine.CloudError("DESIGN_ACCESS_DENIED","Design not found or access denied")
        return row

    def list_for_owner(self,owner_id,limit=8):
        rows=[r for r in self.documents.values() if r["owner_id"]==owner_id]
        rows.sort(key=lambda r:r["handle"],reverse=True)
        return [{
            "design_id":r["handle"],"title":r["title"],"revision":r["version"],
            "item_count":len((r["solution"] or {}).get("items",[])),
            "updated_at":r["created_at"],"expires_at":r["expires_at"]
        } for r in rows[:limit]]

    def mutate(self,handle,owner_id,transform,allow_undo=False,expected_revision=None):
        row=self.get_for_owner(handle,owner_id)
        if expected_revision is not None and row["version"]!=expected_revision:
            raise engine.CloudError("VERSION_CONFLICT","Stale revision")
        self.history.setdefault(handle,[])
        if allow_undo:
            if not self.history[handle]:
                raise engine.CloudError("UNDO_UNAVAILABLE","No previous revision")
            before=self.history[handle].pop()
            row.update({k:copy.deepcopy(before[k]) for k in
                        ("data","layout","solution","validation")})
            row["version"]+=1
        else:
            data, compiled, _changed=transform(row)
            self.history[handle].append(copy.deepcopy(row))
            row.update({"data":data,"layout":compiled["layout"],
                        "solution":compiled["solution"],"validation":compiled["validation"],
                        "version":row["version"]+1})
        self.documents[handle]=row
        return copy.deepcopy(row)

    def delete(self,handle,owner_id):
        self.get_for_owner(handle,owner_id)
        del self.documents[handle]
        self.history.pop(handle,None)
        for k,v in list(self.retry_keys.items()):
            if v[0]==handle:
                del self.retry_keys[k]
