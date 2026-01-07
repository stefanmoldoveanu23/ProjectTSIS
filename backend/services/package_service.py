from typing import List

from models.package_models import PackageEntry, Package, PackageUpdate, PackageStatus
from utils.firestore import database


def add_package(package_entry: PackageEntry) -> Package:
    document = database.collection("packages").document()

    document.set(package_entry.into_document())

    return Package.from_document(database.collection("packages").document(document.id).get())

def get_packages() -> List[Package]:
    return list(map(lambda package: Package.from_document(package), database.collection("packages").get()))

def get_packages_by_status(status: PackageStatus) -> List[Package]:
    return list(map(lambda package: Package.from_document(package),
                    database.collection("packages").where("status", "==", status.value).get()))

def update_package(package_id: str, package_update: PackageUpdate) -> Package:
    document = database.collection("packages").document(package_id)

    if not document.get().exists:
        raise Exception("Package not found")

    document.update(package_update.into_document())
    return Package.from_document(document.get())

def delete_package(package_id: str):
    document = database.collection("packages").document(package_id)

    if not document.get().exists:
        raise Exception("Package not found")

    document.delete()