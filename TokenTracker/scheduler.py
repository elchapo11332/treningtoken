"""
Scheduling system for automated Telegram bot posts
Handles timing, execution, and error recovery for regular updates
"""

import asyncio
import logging
from datetime import datetime, time, timedelta
from typing import Optional

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger
from apscheduler.events import EVENT_JOB_ERROR, EVENT_JOB_EXECUTED

from config import Config
from telegram_bot import TrendingTokensBot

logger = logging.getLogger(__name__)

class BotScheduler:
    """Manages scheduled execution of bot updates"""
    
    def __init__(self, bot: TrendingTokensBot, config: Config):
        self.bot = bot
        self.config = config
        self.scheduler = AsyncIOScheduler()
        self.is_running = False
        
        # Setup event listeners
        self.scheduler.add_listener(self._job_executed, EVENT_JOB_EXECUTED)
        self.scheduler.add_listener(self._job_error, EVENT_JOB_ERROR)
        
    async def start(self):
        """Start the scheduler"""
        try:
            logger.info("Starting bot scheduler...")
            
            # Send startup message
            await self.bot.send_startup_message()
            
            # Add scheduled job
            self._add_scheduled_job()
            
            # Send immediate update if configured
            if self.config.IMMEDIATE_START:
                logger.info("Sending immediate update...")
                await self.bot.send_trending_update()
            
            # Start scheduler
            self.scheduler.start()
            self.is_running = True
            
            logger.info("Scheduler started successfully")
            logger.info(f"Next update scheduled for: {self._get_next_run_time()}")
            
            # Keep running
            await self._run_forever()
            
        except Exception as e:
            logger.error(f"Error starting scheduler: {e}", exc_info=True)
            await self.stop()
    
    def _add_scheduled_job(self):
        """Add the trending update job to scheduler"""
        if self.config.POST_INTERVAL_MINUTES > 0:
            # Interval-based scheduling (every minute)
            trigger = IntervalTrigger(minutes=self.config.POST_INTERVAL_MINUTES)
            job_id = "trending_update_interval"
        else:
            # Daily scheduling at specific time
            schedule_time = self.config.get_schedule_time()
            hour, minute = map(int, schedule_time.split(':'))
            trigger = CronTrigger(hour=hour, minute=minute)
            job_id = "trending_update_daily"
        
        self.scheduler.add_job(
            self._execute_trending_update,
            trigger=trigger,
            id=job_id,
            name="Trending Tokens Update",
            max_instances=1,
            coalesce=True,
            misfire_grace_time=300  # 5 minutes grace period
        )
        
        logger.info(f"Scheduled job added: {job_id}")
    
    async def _execute_trending_update(self):
        """Execute trending update with error handling"""
        logger.info("Executing scheduled trending update...")
        
        try:
            success = await self.bot.send_trending_update()
            
            if success:
                logger.info("Scheduled update completed successfully")
            else:
                logger.warning("Scheduled update failed")
                
        except Exception as e:
            logger.error(f"Error during scheduled update: {e}", exc_info=True)
    
    def _job_executed(self, event):
        """Handle successful job execution"""
        logger.info(f"Job executed successfully: {event.job_id}")
        logger.info(f"Next run time: {self._get_next_run_time()}")
    
    def _job_error(self, event):
        """Handle job execution errors"""
        logger.error(f"Job execution failed: {event.job_id}")
        logger.error(f"Error: {event.exception}")
        
        # Schedule retry after delay
        asyncio.create_task(self._schedule_retry())
    
    async def _schedule_retry(self, delay_minutes: int = 15):
        """Schedule a retry after error"""
        logger.info(f"Scheduling retry in {delay_minutes} minutes...")
        
        await asyncio.sleep(delay_minutes * 60)
        
        try:
            await self.bot.send_trending_update()
            logger.info("Retry update completed successfully")
        except Exception as e:
            logger.error(f"Retry update failed: {e}")
    
    def _get_next_run_time(self) -> Optional[str]:
        """Get next scheduled run time"""
        try:
            jobs = self.scheduler.get_jobs()
            if jobs:
                next_run = jobs[0].next_run_time
                if next_run:
                    return next_run.strftime("%Y-%m-%d %H:%M:%S UTC")
            return None
        except Exception:
            return None
    
    async def _run_forever(self):
        """Keep the scheduler running indefinitely"""
        try:
            while self.is_running:
                await asyncio.sleep(60)  # Check every minute
                
                # Health check
                if not self.scheduler.running:
                    logger.warning("Scheduler stopped unexpectedly, attempting restart...")
                    self.scheduler.start()
                    
        except KeyboardInterrupt:
            logger.info("Received shutdown signal")
        except Exception as e:
            logger.error(f"Error in scheduler loop: {e}")
        finally:
            await self.stop()
    
    async def stop(self):
        """Stop the scheduler gracefully"""
        if self.is_running:
            logger.info("Stopping scheduler...")
            
            try:
                # Send shutdown message
                await self.bot.send_shutdown_message()
            except Exception as e:
                logger.error(f"Error sending shutdown message: {e}")
            
            # Stop scheduler
            if self.scheduler.running:
                self.scheduler.shutdown(wait=True)
            
            # Cleanup bot resources
            await self.bot.cleanup()
            
            self.is_running = False
            logger.info("Scheduler stopped")
    
    def get_status(self) -> dict:
        """Get current scheduler status"""
        jobs = self.scheduler.get_jobs()
        
        return {
            'running': self.is_running,
            'scheduler_running': self.scheduler.running if hasattr(self.scheduler, 'running') else False,
            'jobs_count': len(jobs),
            'next_run_time': self._get_next_run_time(),
            'job_details': [
                {
                    'id': job.id,
                    'name': job.name,
                    'next_run': job.next_run_time.isoformat() if job.next_run_time else None
                }
                for job in jobs
            ]
        }
    
    async def trigger_manual_update(self) -> bool:
        """Manually trigger an update outside of schedule"""
        logger.info("Manual update triggered")
        try:
            return await self.bot.send_trending_update()
        except Exception as e:
            logger.error(f"Manual update failed: {e}")
            return False
