from fastapi import FastAPI, Path, HTTPException,Query
import json
app=FastAPI()

def load_data():
    with open('patient.json', 'r') as f:
        data=json.load(f)
    return data
    
@app.get("/")
def hello():
    return {"message":"Patient management system"}
@app.get("/about")
def  about():
    return {
        'message':'This is a patient management system built using FastAPI. It allows you to manage patient records, including their personal information, medical history, and appointments. You can perform CRUD operations on patient data and retrieve information as needed.'
    }
@app.get("/view")
def view():
    return load_data()
@app.get("/patient/{patient_id}")
def view_patient(patient_id:str=Path(..., description="The ID of the patient to retrieve",example="P001")):
    data=load_data()
    if(patient_id in data):
        return data[patient_id]
    raise HTTPException(status_code=404, detail="Patient not found")

@app.get("/sort")
def sort_patients(sort_by:str=Query(..., description="sort on basis of height ,weight ,bmi"), order: str=Query("asc", description="sort order: asc or desc")):
    
    valid_fields=["height","weight","bmi"]
    if(sort_by not in valid_fields):
        raise HTTPException(status_code=400, detail=f"Invalid sort field select from {valid_fields}")
    if(order not in ["asc","desc"]):
        raise HTTPException(status_code=400, detail="Invalid sort order select from ['asc','desc']")
    data=load_data()
    sort_order=True if order=="desc" else False
    sorted_data=sorted(data.values(),key=lambda x:x[sort_by],reverse=sort_order)
    return sorted_data
    