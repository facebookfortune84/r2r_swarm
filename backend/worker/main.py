import asyncio
import logging
from sqlmodel import Session, select
from backend.shared.db.session import engine
from backend.shared.swarm.models import Task, TaskStatus
from backend.shared.swarm.engine import SwarmEngine
from backend.shared.config.settings import settings
from datetime import datetime

logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger("worker")

async def process_task(task_id: int):
    with Session(engine) as session:
        task = session.get(Task, task_id)
        if not task:
            return
            
        task.status = TaskStatus.RUNNING
        task.started_at = datetime.utcnow()
        session.add(task)
        session.commit()
        
        logger.info(f"Worker processing task {task_id}: {task.goal}")
        
        try:
            swarm = SovereignSwarm(task.user_id)
            await swarm.execute_task(task)
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.utcnow()
        except Exception as e:
            logger.error(f"Task {task_id} failed: {e}")
            task.status = TaskStatus.FAILED
            task.error = str(e)
            task.completed_at = datetime.utcnow()
            
        session.add(task)
        session.commit()

async def worker_loop():
    logger.info("Worker started, polling for tasks...")
    while True:
        with Session(engine) as session:
            statement = select(Task).where(Task.status == TaskStatus.PENDING).limit(5)
            tasks = session.exec(statement).all()
            
            if tasks:
                for task in tasks:
                    await process_task(task.id)
            
        await asyncio.sleep(5) # Poll interval

if __name__ == "__main__":
    asyncio.run(worker_loop())
