from typing import List
from fastapi import APIRouter, HTTPException

from models.package_models import NewPackage, PackageUpdate, Package
from services import package_service

router = APIRouter(prefix="/packages", tags=["packages"])

@router.get("", response_model=List[Package])
def get_packages():
    return package_service.get_packages()

@router.post("", response_model=Package)
def create_package(package: NewPackage):
    package_entry = package.into_entry()

    return package_service.add_package(package_entry)

@router.patch("/{package_id}", response_model=Package)
def update_package(package_id: str, package: PackageUpdate):
    try:
        return package_service.update_package(package_id, package)
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.delete("/{package_id}")
def delete_package(package_id: str):
    try:
        package_service.delete_package(package_id)
        return { "message": "Package deleted successfully" }
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))