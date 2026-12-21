
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

import strawberry

@strawberry.input
class Filter:
    field: str
    value: str
    comparator: str


@strawberry.input
class Search:
    query: str
    columns: List[str]
    
    
@strawberry.input
class GroupSchema:
    field: str
    format: Optional[str] = None
    
        
@strawberry.input
class GroupSchemaFunction:
    field: str
    function: str


@strawberry.input
class PaginationParams:
    page: int
    pageSize: int
    sortBy: Optional[str] = "name"
    sortOrder: Optional[str] = "asc"
    groupBy: Optional[List[GroupSchema]] = None
    groupFunctions: Optional[List[GroupSchemaFunction]] = None
    search: Optional[Search] = None
    filters: Optional[List[Filter]] = None

class ExportColumn(BaseModel):
    field: str
    header: str
    value_mapping: Optional[Dict[str, Any]] = None

class ExportRequest(BaseModel):
    model_name: str
    columns: List[ExportColumn] = Field(
        ..., min_length=1
    )

    search_query: Optional[str] = None
    search_columns: List[str] = Field(default_factory=list)

    filters: List[Filter] = Field(default_factory=list)

    sortBy: Optional[str] = "updated_at"
    sortOrder: Optional[str] = "asc"

    max_rows: int = Field(
        default=50000,
        ge=1,
        le=1000000
    )

    sheet_name: str = "Report"
    filename: Optional[str] = None

    def to_pagination_params(self):

        return PaginationParams(
            page=1,
            pageSize=10,
            sortBy=self.sortBy,
            sortOrder=self.sortOrder,
            search=Search(
                query=self.search_query or "",
                columns=self.search_columns
            ) if self.search_query else None,
            filters=self.filters or None,
        )
