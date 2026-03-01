import logging
from sqlmodel import Session, select
from backend.shared.db.session import engine, init_db
from backend.shared.roles.seeder import RoleSeeder
from backend.shared.config.settings import settings
import subprocess
import sys

logger = logging.getLogger("repair_tool")
logging.basicConfig(level=logging.INFO)

class RepairTool:
    @staticmethod
    def run_migrations():
        """Ensure the database schema is up to date."""
        logger.info("Initializing database schema...")
        try:
            init_db()
            logger.info("[OK] Database schema initialized.")
        except Exception as e:
            logger.error(f"[FAIL] Database initialization failed: {e}")
            return False
        return True

    @staticmethod
    def seed_data():
        """Seed essential roles, tools, and content."""
        logger.info("Seeding default roles, tools, and sequences...")
        try:
            RoleSeeder.seed(user_id=1)
            from backend.shared.outreach.seeder import ContentSeeder
            ContentSeeder.seed(user_id=1)
            logger.info("[OK] All default data seeded.")
        except Exception as e:
            logger.error(f"[FAIL] Data seeding failed: {e}")
            return False
        return True

    @staticmethod
    def check_dependencies():
        """Verify external service connectivity."""
        logger.info("Checking core dependencies...")
        results = {"database": False, "redis": False, "chroma": False}
        
        # DB
        try:
            with Session(engine) as session:
                session.exec(select(1)).first()
            results["database"] = True
        except: pass

        # Redis
        try:
            import redis
            r = redis.from_url(settings.REDIS_URL)
            r.ping()
            results["redis"] = True
        except: pass
        
        for dep, ok in results.items():
            status = "OK" if ok else "FAILED"
            logger.info(f"Dependency {dep}: {status}")
            
        return all(results.values())

    @classmethod
    def full_repair(cls):
        """Execute a full repair cycle."""
        logger.info("Starting Full Repair Cycle...")
        success = True
        success &= cls.run_migrations()
        success &= cls.seed_data()
        success &= cls.check_dependencies()
        
        if success:
            logger.info("Full Repair Cycle Completed Successfully.")
        else:
            logger.error("Full Repair Cycle encountered errors.")
        return success

if __name__ == "__main__":
    RepairTool.full_repair()
