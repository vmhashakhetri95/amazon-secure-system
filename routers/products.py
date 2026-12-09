from fastapi import APIRouter, Depends, HTTPException, status

from database import supabase
from models.product import ProductCreate, ProductUpdate
from security.permissions import require_roles

router = APIRouter(prefix="/products", tags=["Products"])

#Everybody can view products

@router.get("/")
def get_products():
    result=supabase.table("products").select("*").execute()
    return result.data

#Only seller and admins can create products

@router.post("/",status_code=status.HTTP_201_CREATED)
def create_product(
    product: ProductCreate,
    current_user: dict=Depends(require_roles("seller","admin"))
):
    product_data=product.model_dump()


    #seller id from authen. User

    product_data["seller_id"]=current_user["id"]

    result=(
        supabase.table("products").insert(product_data).execute()
              )
    return result.data[0]

# seller update their products
#Admins update any product

@router.put("/{product_id}")
def update_product(
    product_id:int,
    product:ProductUpdate,
    current_user: dict=Depends(require_roles("seller","admin"))
):
    existing=(
        supabase.table("products")
        .select("*")
        .eq("id", product_id)
        .limit(1)
        .execute()
    )

    if not existing.data:
        raise HTTPException(status_code=404, detail="Product not found")

    product_record=existing.data[0]

    if(
        current_user["role"]=="seller"
        and product_record["seller_id"]!=current_user["id"]
    ):
        raise HTTPException(
            status_code=403,
            detail="You can only update your own products"
        )
    changes=product.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(
            status_code=400,
            detail="No product fields provided"
        )
    result=(
        supabase.table("products")
        .update(changes)
        .eq("id", product_id)
        .select("*")
        .execute()
    )
    return result.data[0]
#Seller can delete their own products
# Admins can delete any product

@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    current_user: dict= Depends(require_roles("seller","admin"))
):
    existing=(supabase.table("products")
              .select("*")
              .eq("id",product_id)
              .limit(1)
              .execute()
              )
    if not existing.data:
        raise HTTPException(status_code=404, detail="Product not found")
    product_record=existing.data[0]

    if(
        current_user["role"]=="seller"
        and product_record["seller_id"]!= current_user["id"]
    ):
        raise HTTPException(
            status_code=403,
            detail="You can only delte your own products"
        )

    supabase.table("products").delete().eq("id",product_id).execute()
    return {"message": "Product deleted successfully"}
