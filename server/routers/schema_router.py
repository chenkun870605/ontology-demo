import json
from fastapi import APIRouter, HTTPException, Depends
from ..db import get_db
from ..auth import get_current_user
from ..models import (
    ObjectTypeCreate, ObjectTypeUpdate,
    RelationTypeCreate, RelationTypeUpdate,
    ConstraintCreate, ConstraintUpdate,
)

router = APIRouter(prefix="/api/schema", tags=["schema"], dependencies=[Depends(get_current_user)])


# ─── Object Types ───

@router.get("/object-types")
def list_object_types():
    conn = get_db()
    try:
        rows = conn.execute("SELECT * FROM object_types").fetchall()
        result = []
        for r in rows:
            d = dict(r)
            d["fields"] = json.loads(d["fields"]) if d["fields"] else []
            count = conn.execute("SELECT COUNT(*) FROM objects WHERE type = ?", (d["id"],)).fetchone()[0]
            d["instance_count"] = count
            result.append(d)
        return {"items": result, "total": len(result)}
    finally:
        conn.close()


@router.get("/object-types/{type_id}")
def get_object_type(type_id: str):
    conn = get_db()
    try:
        row = conn.execute("SELECT * FROM object_types WHERE id = ?", (type_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail=f"对象类型 {type_id} 不存在")
        d = dict(row)
        d["fields"] = json.loads(d["fields"]) if d["fields"] else []
        d["instance_count"] = conn.execute("SELECT COUNT(*) FROM objects WHERE type = ?", (type_id,)).fetchone()[0]
        return d
    finally:
        conn.close()


@router.post("/object-types")
def create_object_type(body: ObjectTypeCreate):
    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO object_types (id, name, name_cn, description, parent_type, source_system, fields) VALUES (?,?,?,?,?,?,?)",
            (body.id, body.name, body.name_cn, body.description, body.parent_type, body.source_system,
             json.dumps(body.fields) if body.fields else None)
        )
        conn.commit()
        return {"id": body.id, "message": "创建成功"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()


@router.put("/object-types/{type_id}")
def update_object_type(type_id: str, body: ObjectTypeUpdate):
    conn = get_db()
    try:
        existing = conn.execute("SELECT id FROM object_types WHERE id = ?", (type_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail=f"对象类型 {type_id} 不存在")
        updates = []
        params = []
        for field in ["name", "name_cn", "description", "parent_type", "source_system"]:
            val = getattr(body, field)
            if val is not None:
                updates.append(f"{field} = ?")
                params.append(val)
        if body.fields is not None:
            updates.append("fields = ?")
            params.append(json.dumps(body.fields))
        if updates:
            params.append(type_id)
            conn.execute(f"UPDATE object_types SET {', '.join(updates)} WHERE id = ?", params)
            conn.commit()
        return {"id": type_id, "message": "更新成功"}
    finally:
        conn.close()


@router.delete("/object-types/{type_id}")
def delete_object_type(type_id: str):
    conn = get_db()
    try:
        count = conn.execute("SELECT COUNT(*) FROM objects WHERE type = ?", (type_id,)).fetchone()[0]
        if count > 0:
            raise HTTPException(status_code=400, detail=f"该类型下有 {count} 个实例，无法删除")
        conn.execute("DELETE FROM object_types WHERE id = ?", (type_id,))
        conn.commit()
        return {"message": "删除成功"}
    finally:
        conn.close()


# ─── Relation Types ───

@router.get("/relation-types")
def list_relation_types():
    conn = get_db()
    try:
        rows = conn.execute("SELECT * FROM relation_types").fetchall()
        result = []
        for r in rows:
            d = dict(r)
            d["valid_paths"] = json.loads(d["valid_paths"]) if d["valid_paths"] else []
            d["metadata_fields"] = json.loads(d["metadata_fields"]) if d["metadata_fields"] else []
            result.append(d)
        return {"items": result, "total": len(result)}
    finally:
        conn.close()


@router.post("/relation-types")
def create_relation_type(body: RelationTypeCreate):
    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO relation_types (id, name, name_cn, description, valid_paths, cardinality, metadata_fields) VALUES (?,?,?,?,?,?,?)",
            (body.id, body.name, body.name_cn, body.description,
             json.dumps(body.valid_paths) if body.valid_paths else None,
             body.cardinality,
             json.dumps(body.metadata_fields) if body.metadata_fields else None)
        )
        conn.commit()
        return {"id": body.id, "message": "创建成功"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()


@router.put("/relation-types/{rel_id}")
def update_relation_type(rel_id: str, body: RelationTypeUpdate):
    conn = get_db()
    try:
        existing = conn.execute("SELECT id FROM relation_types WHERE id = ?", (rel_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail=f"关系类型 {rel_id} 不存在")
        updates = []
        params = []
        for field in ["name", "name_cn", "description", "cardinality"]:
            val = getattr(body, field)
            if val is not None:
                updates.append(f"{field} = ?")
                params.append(val)
        if body.valid_paths is not None:
            updates.append("valid_paths = ?")
            params.append(json.dumps(body.valid_paths))
        if body.metadata_fields is not None:
            updates.append("metadata_fields = ?")
            params.append(json.dumps(body.metadata_fields))
        if updates:
            params.append(rel_id)
            conn.execute(f"UPDATE relation_types SET {', '.join(updates)} WHERE id = ?", params)
            conn.commit()
        return {"id": rel_id, "message": "更新成功"}
    finally:
        conn.close()


@router.delete("/relation-types/{rel_id}")
def delete_relation_type(rel_id: str):
    conn = get_db()
    try:
        count = conn.execute("SELECT COUNT(*) FROM relations WHERE relation_type = ?", (rel_id,)).fetchone()[0]
        if count > 0:
            raise HTTPException(status_code=400, detail=f"该关系类型下有 {count} 条关系，无法删除")
        conn.execute("DELETE FROM relation_types WHERE id = ?", (rel_id,))
        conn.commit()
        return {"message": "删除成功"}
    finally:
        conn.close()


# ─── Constraints ───

@router.get("/constraints")
def list_constraints():
    conn = get_db()
    try:
        rows = conn.execute("SELECT * FROM constraints").fetchall()
        return {"items": [dict(r) for r in rows], "total": len(rows)}
    finally:
        conn.close()


@router.post("/constraints")
def create_constraint(body: ConstraintCreate):
    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO constraints (id, category, severity, name, description, rule_logic) VALUES (?,?,?,?,?,?)",
            (body.id, body.category, body.severity, body.name, body.description, body.rule_logic)
        )
        conn.commit()
        return {"id": body.id, "message": "创建成功"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()


@router.put("/constraints/{constraint_id}")
def update_constraint(constraint_id: str, body: ConstraintUpdate):
    conn = get_db()
    try:
        existing = conn.execute("SELECT id FROM constraints WHERE id = ?", (constraint_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail=f"约束规则 {constraint_id} 不存在")
        updates = []
        params = []
        for field in ["category", "severity", "name", "description", "rule_logic"]:
            val = getattr(body, field)
            if val is not None:
                updates.append(f"{field} = ?")
                params.append(val)
        if updates:
            params.append(constraint_id)
            conn.execute(f"UPDATE constraints SET {', '.join(updates)} WHERE id = ?", params)
            conn.commit()
        return {"id": constraint_id, "message": "更新成功"}
    finally:
        conn.close()


@router.delete("/constraints/{constraint_id}")
def delete_constraint(constraint_id: str):
    conn = get_db()
    try:
        conn.execute("DELETE FROM constraints WHERE id = ?", (constraint_id,))
        conn.commit()
        return {"message": "删除成功"}
    finally:
        conn.close()
