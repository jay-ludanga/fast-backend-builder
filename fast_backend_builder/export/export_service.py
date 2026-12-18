

from io import BytesIO
from typing import Optional
from pathlib import Path

from fastapi import HTTPException
from fastapi.responses import StreamingResponse
from fast_backend_builder.utils.error_logging import log_exception

from fast_backend_builder.common.request.schemas import ExportRequest

EXCEL_MEDIA_TYPE = (
    "application/vnd.openxmlformats-officedocument."
    "spreadsheetml.sheet"
)


async def export_excel_response(
    controller,
    request: ExportRequest,
    filename: Optional[str] = None,
) -> StreamingResponse:
    """
    Generic Excel export handler.

    Args:
        controller: Any GQLBaseCRUD controller.
        request: Dynamic export configuration.
        filename: Optional download filename.

    Returns:
        StreamingResponse containing Excel file.
    """

    try:
        excel_data = await controller.export_excel(
            columns=request.columns,
            pagination_params=request.to_pagination_params(),
            max_rows=request.max_rows,
            sheet_name=request.sheet_name,
        )

        export_filename = (
            filename
            or request.filename
            or f"{controller.model.__name__.lower()}_report.xlsx"
        )

        # Ensure filename has .xlsx extension.
        if not export_filename.lower().endswith(".xlsx"):
            export_filename += ".xlsx"

        # Prevent header injection.
        export_filename = Path(export_filename).name

        return StreamingResponse(
            BytesIO(excel_data),
            media_type=EXCEL_MEDIA_TYPE,
            headers={
                "Content-Disposition": (
                    f'attachment; filename="{export_filename}"'
                ),
                "Content-Length": str(len(excel_data)),
            },
        )

    except ValueError as e:
        log_exception(e)

        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

    except Exception as e:

        log_exception(e)

        raise HTTPException(
            status_code=500,
            detail="Failed to generate Excel report.",
        )
