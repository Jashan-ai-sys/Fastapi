from fastapi import FastAPI, Path, HTTPException,Query
import json
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal,Optional

class Patient(BaseModel):
    id: Annotated[str,Field(...,description="the unique patient id",example="P001")]
    name: Annotated[str,Field(...,description="Full name of the patient",example="John Doe")]
    city: Annotated[str,Field(...,description="City of residence",example="New York")]
    age: Annotated[int,Field(...,gt=0,lt=120,description="Age of the patient",example=30)]
    gender: Annotated[Literal["male", "female", "other"],Field(...,description="Gender of the patient",example="male")]
    height: Annotated[float,Field(...,gt=0,description="Height of the patient in meters",example=1.75)]
    weight: Annotated[float,Field(...,gt=0,description="Weight of the patient in kilograms",example=70.5)]
    @computed_field
    @property
    def bmi(self)->float:
        bmi=self.weight/(self.height**2)
        return round(bmi,2)
    @computed_field
    @property
    def verdict(self)->str:
        if self.bmi<18.5:
            return "Underweight"
        elif self.bmi<25:
            return "Normal weight"
        elif self.bmi<30:
            return "Overweight"
        else:
            return "Obese"    
class PatientUpdate(BaseModel):
    name: Annotated[Optional[str],Field(None)]
    city: Annotated[Optional[str],Field(None)]
    age: Annotated[Optional[int],Field(None)]
    gender: Annotated[Optional[Literal["Male", "Female", "Other"]],Field(None)]
    height: Annotated[Optional[float],Field(None)]
    weight: Annotated[Optional[float],Field(None)] 
        
        


app=FastAPI()

def load_data():
    with open('patient.json', 'r') as f:
        data=json.load(f)
    return data
def save_data(data):
    with open('patient.json','w')as f :
        json.dump(data,f)
    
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
def view_patient(patient_id:str=Path(..., description="The ID of the patient to retrieve",examples=["P001"])):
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
@app.post("/create")
def create_patient(patient:Patient):
    data=load_data()
    if patient.id in data:
        raise HTTPException(status_code=400, detail=f"Patient already exists with this patient id {patient.id}")

    data[patient.id] = patient.model_dump(exclude={'id'})
    save_data(data)
    return JSONResponse(status_code=201, content={"message": "Patient created successfully"})
@app.put("/edit/{patient_id}")
def edit_profile(patient_id: str, patientupdate: PatientUpdate):
    data=load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")
    existing_patient=data[patient_id]
    updated_patient=patientupdate.model_dump(exclude_unset=True)
    for key,value in updated_patient.items():
        existing_patient[key]=value
    existing_patient['id']=patient_id
    patient_pydantic_object=Patient(**existing_patient)
    existing_patient=patient_pydantic_object.model_dump(exclude={'id'})
    data[patient_id]=existing_patient
    save_data(data)
    return JSONResponse(status_code=200, content={"message": "Patient updated successfully"})
@app.delete("/delete/{patient_id}")
def delete_patient(patient_id:str=Path(..., description="The ID of the patient to delete",examples=["P001"])):
    data=load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")
    del data[patient_id]
    save_data(data)
    return JSONResponse(status_code=200, content={"message": "Patient deleted successfully"})
    
    