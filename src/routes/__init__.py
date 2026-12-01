from fastapi import APIRouter

# Routes
from src.routes.categories import router as categories_router
from src.routes.orders import router as orders_router
from src.routes.products import router as products_router
from src.routes.users import router as users_router

router = APIRouter()
router.include_router(products_router)
router.include_router(categories_router)
router.include_router(orders_router)
router.include_router(users_router)
