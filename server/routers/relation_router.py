import json
from fastapi import APIRouter, HTTPException, Depends, Query
from ..db import get_db
from ..auth import get_current_user
from ..models import RelationCreate, RelationUpdate

router = APIRouter(prefix="/api/relations", tags=["relations"], dependencies=[Depends(get_current_user)])


@router.get("")
def list_relations(
    source_id: str = Query("", description="按源对象筛选"),
    target_id: str = Query("", description="按目标对象筛选"),
    relation_type: str = Query("", description="按关系类型筛选"),
    handshake_status: str = Query("", description="按握手状态筛选"),
):
    conn = get_db()
    try:
        sql = """
            SELECT r.*, s.name as source_name, s.type as source_type,
                   t.name as target_name, t.type as target_type
            FROM relations r
            JOIN objects s ON r.source_id = s.id
            JOIN objects t ON r.target_id = t.id
            WHERE 1=1
        """
        params = []
        if source_id:
            sql += " AND r.source_id = ?"
            params.append(source_id)
        if target_id:
            sql += " AND r.target_id = ?"
            params.append(target_id)
        if relation_type:
            sql += " AND r.relation_type = ?"
            params.append(relation_type)
        if handshake_status:
            sql += " AND r.handshake_status = ?"
            params.append(handshake_status)
        sql += " ORDER BY r.id DESC"
        rows = conn.execute(sql, params).fetchall()
        return {"items": [dict(r) for r in rows], "total": len(rows)}
    finally:
        conn.close()


@router.post("")
def create_relation(body: RelationCreate):
    conn = get_db()
    try:
        source = conn.execute("SELECT type FROM objects WHERE id = ?", (body.source_id,)).fetchone()
        if not source:
            raise HTTPException(status_code=400, detail=f"源对象 {body.source_id} 不存在")
        target = conn.execute("SELECT type FROM objects WHERE id = ?", (body.target_id,)).fetchone()
        if not target:
            raise HTTPException(status_code=400, detail=f"目标对象 {body.target_id} 不存在")

        rel_type = conn.execute("SELECT valid_paths FROM relation_types WHERE id = ?", (body.relation_type,)).fetchone()
        if not rel_type:
            raise HTTPException(status_code=400, detail=f"关系类型 {body.relation_type} 不存在")

        valid_paths = json.loads(rel_type["valid_paths"]) if rel_type["valid_paths"] else []
        if valid_paths:
            source_type = source["type"]
            target_type = target["type"]
            path_valid = any(
                (p["source_type"] in (source_type, "*")) and (p["target_type"] in (target_type, "*"))
                for p in valid_paths
            )
            if not path_valid:
                raise HTTPException(
                    status_code=400,
                    detail=f"关系类型 {body.relation_type} 不允许 {source_type} → {target_type}"
                )

        cursor = conn.execute(
            """INSERT INTO relations (source_id, target_id, relation_type, created_by,
               confidence, handshake_status, effective_version, rationale, skip_reason)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (body.source_id, body.target_id, body.relation_type, body.created_by,
             body.confidence, body.handshake_status, body.effective_version, body.rationale, body.skip_reason)
        )
        conn.commit()
        return {"id": cursor.lastrowid, "message": "创建成功"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()


@router.put("/{relation_id}")
def update_relation(relation_id: int, body: RelationUpdate):
    conn = get_db()
    try:
        existing = conn.execute("SELECT id FROM relations WHERE id = ?", (relation_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail=f"关系 {relation_id} 不存在")
        updates = []
        params = []
        for field in ["handshake_status", "confidence", "effective_version", "rationale", "skip_reason"]:
            val = getattr(body, field)
            if val is not None:
                updates.append(f"{field} = ?")
                params.append(val)
        if updates:
            params.append(relation_id)
            conn.execute(f"UPDATE relations SET {', '.join(updates)} WHERE id = ?", params)
            conn.commit()
        return {"id": relation_id, "message": "更新成功"}
    finally:
        conn.close()


@router.delete("/{relation_id}")
def delete_relation(relation_id: int):
    conn = get_db()
    try:
        existing = conn.execute("SELECT id FROM relations WHERE id = ?", (relation_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail=f"关系 {relation_id} 不存在")
        conn.execute("DELETE FROM relations WHERE id = ?", (relation_id,))
        conn.commit()
        return {"message": "删除成功"}
    finally:
        conn.close()
