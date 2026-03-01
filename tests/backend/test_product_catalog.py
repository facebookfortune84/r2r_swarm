import pytest
from backend.shared.licensing.catalog_config import PRODUCT_CATALOG, CatalogCategory
import asyncio

@pytest.mark.asyncio
async def test_catalog_endpoint():
    from backend.core_primary.api.v1.billing import get_catalog
    
    # Test full catalog
    full_catalog = await get_catalog()
    assert len(full_catalog) == len(PRODUCT_CATALOG)
    
    # Test filtering by Category
    saas_items = await get_catalog(category=CatalogCategory.SAAS)
    assert all(item.category == CatalogCategory.SAAS for item in saas_items)
    assert len(saas_items) < len(full_catalog)
    
    # Test item structure
    first_item = full_catalog[0]
    assert hasattr(first_item, "stripe_price_id")
    assert hasattr(first_item, "benefits")
    assert isinstance(first_item.benefits, list)
