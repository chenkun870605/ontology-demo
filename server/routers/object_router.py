import json
import uuid
from fastapi import APIRouter, HTTPException, Depends, Query
from ..db import get_db
from ..auth import get_current_user
from ..models import ObjectCreate, ObjectUpdate

router = APIRouter(prefix="/api/objects", tags=["objects"], dependencies=[Depends(get_current_user)])


@router.get("")
def list_objects(
    q: str = Query("", description="搜索关键词"),
    type: str = Query("", description="按类型筛选"),
    domain: str = Query("", description="按领域筛选"),
    status: str = Query("", description="按状态筛选"),
):
    conn = get_db()
    try:
        sql = "SELECT id, type, name, domain, value, source_system, status FROM objects WHERE 1=1"
        params = []
        if q:
            sql += " AND (id LIKE ? OR name LIKE ?)"
            params += [f"%{q}%", f"%{q}%"]
        if type:
            sql += " AND type = ?"
            params.append(type)
        if domain:
            sql += " AND domain LIKE ?"
            params.append(f"%{domain}%")
        if status:
            sql += " AND status = ?"
            params.append(status)
        sql += " ORDER BY id"
        rows = conn.execute(sql, params).fetchall()
        return {"items": [dict(r) for r in rows], "total": len(rows)}
    finally:
        conn.close()


@router.get("/stats")
def get_stats():
    conn = get_db()
    try:
        type_counts = conn.execute(
            "SELECT type, COUNT(*) as count FROM objects GROUP BY type"
        ).fetchall()
        domain_counts = conn.execute(
            "SELECT domain, COUNT(*) as count FROM objects WHERE domain IS NOT NULL GROUP BY domain"
        ).fetchall()
        total = conn.execute("SELECT COUNT(*) FROM objects").fetchone()[0]
        total_relations = conn.execute("SELECT COUNT(*) FROM relations").fetchone()[0]
        return {
            "total_objects": total,
            "total_relations": total_relations,
            "by_type": {r["type"]: r["count"] for r in type_counts},
            "by_domain": {r["domain"]: r["count"] for r in domain_counts},
        }
    finally:
        conn.close()


@router.get("/{object_id}")
def get_object(object_id: str):
    conn = get_db()
    try:
        obj = conn.execute("SELECT * FROM objects WHERE id = ?", (object_id,)).fetchone()
        if not obj:
            raise HTTPException(status_code=404, detail=f"对象 {object_id} 不存在")
        d = dict(obj)
        d["extra"] = json.loads(d["extra"]) if d["extra"] else {}

        outgoing = conn.execute("""
            SELECT r.id as rel_id, r.relation_type, r.target_id, o.name as target_name,
                   o.type as target_type, r.confidence, r.handshake_status, r.effective_version, r.rationale
            FROM relations r JOIN objects o ON r.target_id = o.id
            WHERE r.source_id = ? ORDER BY r.relation_type
        """, (object_id,)).fetchall()

        incoming = conn.execute("""
            SELECT r.id as rel_id, r.relation_type, r.source_id, o.name as source_name,
                   o.type as source_type, r.confidence, r.handshake_status, r.effective_version, r.rationale
            FROM relations r JOIN objects o ON r.source_id = o.id
            WHERE r.target_id = ? ORDER BY r.relation_type
        """, (object_id,)).fetchall()

        d["outgoing_relations"] = [dict(r) for r in outgoing]
        d["incoming_relations"] = [dict(r) for r in incoming]
        return d
    finally:
        conn.close()


@router.post("")
def create_object(body: ObjectCreate):
    conn = get_db()
    try:
        obj_type = conn.execute("SELECT id FROM object_types WHERE id = ?", (body.type,)).fetchone()
        if not obj_type:
            raise HTTPException(status_code=400, detail=f"对象类型 {body.type} 不存在")
        obj_id = body.id or f"{body.type[:3].upper()}-{uuid.uuid4().hex[:6]}"
        conn.execute(
            "INSERT INTO objects (id, type, name, domain, value, source_system, status, extra) VALUES (?,?,?,?,?,?,?,?)",
            (obj_id, body.type, body.name, body.domain, body.value, body.source_system, body.status,
             json.dumps(body.extra) if body.extra else None)
        )
        conn.commit()
        return {"id": obj_id, "message": "创建成功"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()


@router.put("/{object_id}")
def update_object(object_id: str, body: ObjectUpdate):
    conn = get_db()
    try:
        existing = conn.execute("SELECT id FROM objects WHERE id = ?", (object_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail=f"对象 {object_id} 不存在")
        updates = []
        params = []
        for field in ["name", "domain", "value", "source_system", "status"]:
            val = getattr(body, field)
            if val is not None:
                updates.append(f"{field} = ?")
                params.append(val)
        if body.extra is not None:
            updates.append("extra = ?")
            params.append(json.dumps(body.extra))
        if updates:
            params.append(object_id)
            conn.execute(f"UPDATE objects SET {', '.join(updates)} WHERE id = ?", params)
            conn.commit()
        return {"id": object_id, "message": "更新成功"}
    finally:
        conn.close()


@router.delete("/{object_id}")
def delete_object(object_id: str):
    conn = get_db()
    try:
        rel_count = conn.execute(
            "SELECT COUNT(*) FROM relations WHERE source_id = ? OR target_id = ?",
            (object_id, object_id)
        ).fetchone()[0]
        if rel_count > 0:
            raise HTTPException(status_code=400, detail=f"该对象有 {rel_count} 条关系，请先删除关系")
        conn.execute("DELETE FROM objects WHERE id = ?", (object_id,))
        conn.commit()
        return {"message": "删除成功"}
    finally:
        conn.close()
