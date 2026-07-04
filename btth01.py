from fastapi import FastAPI,HTTPException,status
from pydantic import BaseModel,Field
from typing import Optional
from enum import Enum
app=FastAPI()
carriers = [
    {"id": 1, "code": "GHN", "name": "Giao Hang Nhanh", "max_weight_capacity": 5000, "status": "ACTIVE"},
    {"id": 2, "code": "GHTK", "name": "Giao Hang Tiet Kiem", "max_weight_capacity": 3000, "status": "ACTIVE"},
    {"id": 3, "code": "VTP", "name": "Viettel Post", "max_weight_capacity": 10000, "status": "SUSPENDED"}
]

shipments = [
    {
        "id": 1,
        "carrier_id": 1,
        "order_reference": "ORD-2026-001",
        "total_weight": 4200,
        "dispatch_date": "2026-07-01",
        "shift": "MORNING"
    }
]
class StatusDxD(str,Enum):
    Active="ACTIVE"
    Suspended="SUSPENDED"
    Inactive="INACTIVE"

class ShiftDxD(str,Enum):
    Morning="MORNING"
    Afternoon="AFTERNOON"
    Night="NIGHT"

class CarriersDxD(BaseModel):
    code:str=Field(...,min_length=1)
    name:str=Field(...,min_length=3)
    max_weight_capacity:int=Field(...,gt=0)
    status:StatusDxD

class ShipmentsDxD(BaseModel):
    carrier_id:int=Field(...,gt=0)
    order_reference:str=Field(...,min_length=1)
    total_weight:int=Field(...,gt=0)
    dispatch_date:str=Field(...,min_length=1)
    shift:ShiftDxD

@app.post("/carriers")
def post_carriers(carriers_data:CarriersDxD):
    for item in carriers:
        if item["code"]==carriers_data.code:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='Carriers code already exists')
    new_id=max([item["id"] for item in carriers],default=0)+1
    new_carriers={
        "id":new_id,
        "code":carriers_data.code,
        "name":carriers_data.name,
        "max_weight_capacity":carriers_data.max_weight_capacity,
        "status":carriers_data.status
    }
    carriers.append(new_carriers)
    return new_carriers

@app.get("/carriers")
def get_carriers():
    return carriers

@app.get("/carriers/{carrier_id}")
def get_carriers_id(carrier_id:int):
    for item in carriers:
        if item["id"]==carrier_id:
            return item
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='Carriers not found')
    
@app.put("/carriers/{carrier_id}")
def put_carriers(carrier_id:int,carriers_data:CarriersDxD):
    flag=None
    for item in carriers:
        if item["id"]==carrier_id:
            flag=item
        if item["code"]==carriers_data.code and item["id"]!=carrier_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='Carriers code already exists')
    if flag==None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='Carriers not found')
    flag["code"]=carriers_data.code
    flag["name"]=carriers_data.name
    flag["max_weight_capacity"]=carriers_data.max_weight_capacity
    flag["status"]=carriers_data.status
    return flag

@app.delete("/carriers/{carrier_id}")
def delete_carriers(carrier_id:int):
    for item in carriers:
        if item["id"]==carrier_id:
            carriers.remove(item)
            return {"message":"Xoá thành công"}
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='Carriers not found')

@app.post("/shipments", status_code=status.HTTP_201_CREATED)
def post_shipments(shipments_data:ShipmentsDxD):
    flag=None
    for item in carriers:
        if item["id"]==shipments_data.carrier_id:
            flag=item
            break
    if not flag:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Carrier not found")
    if flag["status"]!="ACTIVE":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Carrier is currently {flag['status']}. Only ACTIVE carriers can accept shipments.")
    if shipments_data.total_weight > flag["max_weight_capacity"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Total weight ({shipments_data.total_weight})")
    for item in shipments:
        if (item["carrier_id"]==shipments_data.carrier_id and item["dispatch_date"]==shipments_data.dispatch_date and item["shift"]==shipments_data.shift.value):
             raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This carrier is already assigned to another shipment on the same date and shift.")
    new_id=max([item["id"] for item in shipments],default=0)+1
    new_shipments={
        "id":new_id,
        "carrier_id": shipments_data.carrier_id,
        "order_reference": shipments_data.order_reference,
        "total_weight": shipments_data.total_weight,
        "dispatch_date": shipments_data.dispatch_date,
        "shift": shipments_data.shift.value
    }
    shipments.append(new_shipments)
    return new_shipments

@app.get("/shipments")
def get_shipments():
    return shipments

@app.get("/carriers")
def get_keywork_carriers(
    keyword:Optional[str]=None,
    min_weight:Optional[str]=None,
    status:Optional[str]=None
):
    results = carriers.copy()
    if keyword:
        keyword_lower = keyword.lower()
        results = [
            item for item in results 
            if keyword_lower in item["code"].lower() or keyword_lower in item["name"].lower()
        ]
    if status:
        results = [item for item in results if item["status"] == status.value]
    if min_weight is not None:
        results = [item for item in results if item["max_weight_capacity"] >= min_weight]    
    return results
