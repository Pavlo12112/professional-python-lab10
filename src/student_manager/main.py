import uvicorn

from student_manager.config import get_settings


def main() -> None:  # pragma: no cover
    """Entry point of the `student-manager` console script."""
    settings = get_settings()
    uvicorn.run(
        "student_manager.api:app",
        host=settings.host,
        port=settings.port,
        reload=settings.environment == "development",
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":  # pragma: no cover
    main()
