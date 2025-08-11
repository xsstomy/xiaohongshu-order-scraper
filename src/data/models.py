from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
from enum import Enum


class PageType(Enum):
    SHOP = "shop"
    PRODUCT_LIST = "product_list"
    PRODUCT_DETAIL = "product_detail"
    CONTENT_LIST = "content_list"
    CONTENT_DETAIL = "content_detail"
    LOGIN = "login"
    CAPTCHA = "captcha"
    UNKNOWN = "unknown"


class ContentType(Enum):
    NOTE = "note"
    VIDEO = "video"


@dataclass
class BoundingBox:
    x: int
    y: int
    width: int
    height: int


@dataclass
class DeviceConfig:
    platform: str
    device_name: str
    app_package: str
    app_activity: str
    automation_name: str = "UiAutomator2"
    no_reset: bool = False
    full_reset: bool = False


@dataclass
class ShopMetrics:
    follower_count: int
    like_count: int
    note_count: int
    collection_time: datetime


@dataclass
class ShopData:
    shop_id: str
    shop_name: str
    follower_count: int
    like_count: int
    note_count: int
    description: str
    avatar_url: Optional[str]
    collection_time: datetime
    products: List['ProductData']
    contents: List['ContentData']


@dataclass 
class ProductData:
    product_id: str
    product_name: str
    price: float
    sales_count: int
    like_count: int
    comment_count: int
    image_url: Optional[str]
    product_url: Optional[str]
    collection_time: datetime
    icon_path: Optional[str] = None  # 商品图标本地路径
    position_in_list: Optional[int] = None  # 在商品列表中的位置


@dataclass
class ContentData:
    content_id: str
    title: str
    content_type: ContentType
    publish_time: Optional[datetime]
    like_count: int
    comment_count: int
    collect_count: int
    view_count: int
    is_pinned: bool
    linked_products: List[str]
    collection_time: datetime


@dataclass
class CollectionTask:
    task_id: str
    shop_id: str
    task_type: str
    status: str
    created_time: datetime
    started_time: Optional[datetime]
    completed_time: Optional[datetime]
    error_message: Optional[str]
    retry_count: int = 0


@dataclass
class CollectionResult:
    task_id: str
    success: bool
    data: Optional[ShopData]
    error_message: Optional[str]
    collection_time: datetime
    duration_seconds: float