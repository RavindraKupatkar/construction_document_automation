"""
Main Entry Point - ASB Document Automation System
Manages server lifecycle following SDLC and SOLID principles

Usage:
    python main.py start                    # Start all services
    python main.py stop                     # Stop all services
    python main.py restart                  # Restart all services
    python main.py dev                      # Development mode with auto-reload
    python main.py process                  # Process documents via CLI
    python main.py health                   # Check system health
"""
import sys
import signal
import asyncio
import subprocess
from pathlib import Path
from typing import Optional
import argparse
import time

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import get_settings
from config.dependencies import get_container


class ServerManager:
    """
    Manages the lifecycle of all application services.
    Single Responsibility: Server orchestration only
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.container = get_container()
        self.logger = self.container.logger
        self.api_process: Optional[subprocess.Popen] = None
        self.frontend_process: Optional[subprocess.Popen] = None
        self.db_initialized = False
        self._running = False
        
        # Frontend directory
        self.frontend_dir = Path(__file__).parent / "nextjs-frontend"
    
    def start(self, dev_mode: bool = False):
        """Start all services"""
        self.logger.info("=" * 60)
        self.logger.info(f"Starting {self.settings.app_name} v{self.settings.app_version}")
        self.logger.info("=" * 60)
        
        # Validate configuration
        self._validate_config()
        
        # Initialize database
        self._init_database()
        
        # Start frontend server
        self._start_frontend(dev_mode)
        
        # Start API server (this blocks in dev mode)
        self._start_api(reload=dev_mode)
        
        self.logger.info("=" * 60)
        self.logger.info("[SUCCESS] ALL SERVICES STARTED")
        self.logger.info("=" * 60)
        self.logger.info(f"🎨 Frontend: http://localhost:3000")
        self.logger.info(f"🚀 Backend API: http://localhost:{self.settings.api_port}")
        self.logger.info(f"📚 API Docs: http://localhost:{self.settings.api_port}/docs")
        self.logger.info(f"❤️  Health Check: http://localhost:{self.settings.api_port}/health")
        self.logger.info("=" * 60)
        self.logger.info("Press Ctrl+C to stop all services")
        
        self._running = True
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        # Keep main process alive
        try:
            while self._running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()
    
    def _init_database(self):
        """Initialize SQLite database"""
        if self.db_initialized:
            return
            
        self.logger.info("Initializing database...")
        try:
            from src.infrastructure.storage.sqlite import SQLiteStorage
            
            # Initialize storage (creates tables if needed)
            storage = SQLiteStorage()
            self.db_initialized = True
            self.logger.info("✓ Database initialized")
        except Exception as e:
            self.logger.warning(f"Database initialization warning: {e}")
    
    def _start_frontend(self, dev_mode: bool = False):
        """Start Next.js frontend server"""
        self.logger.info("Starting frontend server...")
        
        try:
            # Check if frontend directory exists
            if not self.frontend_dir.exists():
                self.logger.warning("Frontend directory not found, skipping...")
                return
            
            # Find npm executable
            npm_cmd = "npm"
            if sys.platform == "win32":
                # Try common npm locations on Windows
                npm_paths = [
                    "npm.cmd",
                    r"C:\Program Files\nodejs\npm.cmd",
                    r"C:\Program Files (x86)\nodejs\npm.cmd",
                ]
                for path in npm_paths:
                    try:
                        result = subprocess.run([path, "--version"], capture_output=True)
                        if result.returncode == 0:
                            npm_cmd = path
                            break
                    except:
                        continue
            
            # Check if node_modules exists
            node_modules = self.frontend_dir / "node_modules"
            if not node_modules.exists():
                self.logger.info("Installing frontend dependencies (this may take a minute)...")
                npm_install = subprocess.run(
                    [npm_cmd, "install"],
                    cwd=str(self.frontend_dir),
                    capture_output=True,
                    text=True,
                    shell=True if sys.platform == "win32" else False
                )
                if npm_install.returncode != 0:
                    self.logger.warning(f"npm install failed: {npm_install.stderr}")
                    return
            
            # Start frontend in background
            self.logger.info("Starting Next.js frontend on port 3000...")
            self.frontend_process = subprocess.Popen(
                [npm_cmd, "run", "dev"],
                cwd=str(self.frontend_dir),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                shell=True if sys.platform == "win32" else False,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == "win32" else 0
            )
            
            # Give it time to start
            time.sleep(3)
            
            if self.frontend_process.poll() is None:
                self.logger.info("✓ Frontend server started")
            else:
                self.logger.warning("Frontend failed to start")
                
        except FileNotFoundError:
            self.logger.warning("npm not found. Please install Node.js to run frontend.")
        except Exception as e:
            self.logger.warning(f"Failed to start frontend: {e}")
    
    def _start_api(self, reload: bool = False):
        """Start FastAPI server"""
        self.logger.info("Starting API server...")
        
        try:
            import uvicorn
            from src.presentation.api.app import create_app
            
            # Create app instance
            app = create_app()
            
            # Run in separate process if not in dev mode
            if reload:
                self.logger.info("Running in DEVELOPMENT mode with auto-reload")
                uvicorn.run(
                    "src.presentation.api.app:create_app",
                    host=self.settings.api_host,
                    port=self.settings.api_port,
                    reload=True,
                    factory=True
                )
            else:
                self.logger.info("Running in PRODUCTION mode")
                uvicorn.run(
                    app,
                    host=self.settings.api_host,
                    port=self.settings.api_port,
                    workers=self.settings.api_workers
                )
            
        except Exception as e:
            self.logger.error(f"Failed to start API server: {e}")
            raise
    
    def stop(self):
        """Stop all services"""
        self.logger.info("=" * 60)
        self.logger.info("Stopping all services...")
        self.logger.info("=" * 60)
        
        self._running = False
        
        # Stop frontend server
        if self.frontend_process and self.frontend_process.poll() is None:
            self.logger.info("Stopping frontend server...")
            try:
                if sys.platform == "win32":
                    # Windows: kill process tree
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(self.frontend_process.pid)], 
                                 capture_output=True)
                else:
                    self.frontend_process.terminate()
                    self.frontend_process.wait(timeout=5)
                self.logger.info("✓ Frontend server stopped")
            except Exception as e:
                self.logger.warning(f"Error stopping frontend: {e}")
        
        # Stop API server
        if self.api_process and self.api_process.poll() is None:
            self.logger.info("Stopping API server...")
            try:
                self.api_process.terminate()
                self.api_process.wait(timeout=5)
                self.logger.info("✓ API server stopped")
            except Exception as e:
                self.logger.warning(f"Error stopping API: {e}")
        
        # Cleanup container
        try:
            self.container.cleanup()
        except:
            pass
        
        self.logger.info("=" * 60)
        self.logger.info("✅ ALL SERVICES STOPPED")
        self.logger.info("=" * 60)
    
    def restart(self):
        """Restart all services"""
        self.logger.info("Restarting services...")
        self.stop()
        time.sleep(2)
        self.start()
    
    def _validate_config(self):
        """Validate configuration before starting"""
        self.logger.info("Validating configuration...")
        
        # Check directories
        required_dirs = [
            self.settings.input_dir,
            self.settings.output_dir,
            self.settings.templates_dir
        ]
        
        for directory in required_dirs:
            if not directory.exists():
                self.logger.warning(f"Creating directory: {directory}")
                directory.mkdir(parents=True, exist_ok=True)
        
        # Validate API keys (warning only, not blocking)
        if not self.settings.groq_api_key:
            self.logger.warning("GROQ_API_KEY not configured - LLM features may not work")
        
        if not self.settings.google_application_credentials:
            self.logger.warning("GOOGLE_APPLICATION_CREDENTIALS not configured - OCR may not work")
        
        self.logger.info("[OK] Configuration validated")
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        self.logger.info(f"\nReceived signal {signum}")
        self.stop()
        sys.exit(0)
    
    async def health_check(self):
        """Check system health"""
        self.logger.info("=" * 60)
        self.logger.info("SYSTEM HEALTH CHECK")
        self.logger.info("=" * 60)
        
        checks = {
            "Configuration": self._check_config(),
            "Directories": self._check_directories(),
            "API Keys": self._check_api_keys(),
            "Dependencies": self._check_dependencies()
        }
        
        for component, status in checks.items():
            icon = "[OK]" if status else "[FAIL]"
            self.logger.info(f"{icon} {component}: {'OK' if status else 'FAILED'}")
        
        all_healthy = all(checks.values())
        
        self.logger.info("=" * 60)
        if all_healthy:
            self.logger.info("[SUCCESS] SYSTEM HEALTHY")
        else:
            self.logger.info("[WARNING] SOME COMPONENTS NEED ATTENTION")
        self.logger.info("=" * 60)
        
        return all_healthy
    
    def _check_config(self) -> bool:
        """Check configuration is valid"""
        try:
            settings = get_settings()
            return True
        except Exception as e:
            self.logger.error(f"Config check failed: {e}")
            return False
    
    def _check_directories(self) -> bool:
        """Check all required directories exist"""
        required_dirs = [
            self.settings.input_dir,
            self.settings.output_dir,
            self.settings.templates_dir,
            self.settings.logs_dir
        ]
        return all(d.exists() for d in required_dirs)
    
    def _check_api_keys(self) -> bool:
        """Check API keys are configured (warning only)"""
        has_groq = bool(self.settings.groq_api_key)
        has_google = bool(self.settings.google_application_credentials)
        
        if not has_groq:
            self.logger.warning("GROQ_API_KEY not configured")
        if not has_google:
            self.logger.warning("GOOGLE_APPLICATION_CREDENTIALS not configured")
        
        return has_groq and has_google
    
    def _check_dependencies(self) -> bool:
        """Check required dependencies are installed"""
        required = {
            "fastapi": "fastapi",
            "uvicorn": "uvicorn",
            "pydantic": "pydantic",
            "python-docx": "docx",
            "groq": "groq",
            "google-cloud-vision": "google.cloud.vision"
        }
        
        missing = []
        for package_name, import_name in required.items():
            try:
                __import__(import_name)
            except ImportError:
                missing.append(package_name)
        
        if missing:
            self.logger.error(f"Missing dependencies: {', '.join(missing)}")
            return False
        
        return True


async def process_documents_cli(args):
    """Process documents via CLI"""
    from src.application.process_documents import DocumentProcessingService
    
    container = get_container()
    service = container.get_document_processor()
    
    container.logger.info("=" * 60)
    container.logger.info("PROCESSING DOCUMENTS (CLI MODE)")
    container.logger.info("=" * 60)
    
    # Use provided files or defaults
    boq_file = args.boq or "input/ASB - BOQ Extract.docx"
    project_file = args.project or "input/ASB Mini Project Details.docx"
    wir_file = args.wir or "input/Test 10 WIR.png"
    
    container.logger.info(f"BOQ: {boq_file}")
    container.logger.info(f"Project: {project_file}")
    container.logger.info(f"WIR: {wir_file}")
    container.logger.info("=" * 60)
    
    # Process
    result = await service.process(
        boq_file=boq_file,
        project_details_file=project_file,
        wir_image=wir_file
    )
    
    # Display results
    container.logger.info("=" * 60)
    container.logger.info("RESULTS")
    container.logger.info("=" * 60)
    container.logger.info(f"Status: {result['message']}")
    container.logger.info(f"Processing Time: {result['processing_time']:.2f}s")
    
    if result['success']:
        container.logger.info("\n✅ Generated Documents:")
        for doc_type, path in result['output_files'].items():
            container.logger.info(f"  • {doc_type}: {path}")
    else:
        container.logger.info("\n❌ Errors:")
        for error in result['errors']:
            container.logger.info(f"  • {error}")
    
    container.logger.info("=" * 60)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="ASB Document Automation System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py start                    Start all services
  python main.py dev                      Development mode with auto-reload
  python main.py process                  Process with default files
  python main.py process --boq file.docx  Process with custom files
  python main.py health                   Check system health
        """
    )
    
    parser.add_argument(
        "command",
        choices=["start", "stop", "restart", "dev", "process", "health"],
        help="Command to execute"
    )
    
    parser.add_argument("--boq", help="BOQ file path (for process command)")
    parser.add_argument("--project", help="Project details file path (for process command)")
    parser.add_argument("--wir", help="WIR image path (for process command)")
    
    args = parser.parse_args()
    
    # Create server manager
    manager = ServerManager()
    
    try:
        if args.command == "start":
            manager.start(dev_mode=False)
        
        elif args.command == "dev":
            manager.start(dev_mode=True)
        
        elif args.command == "stop":
            manager.stop()
        
        elif args.command == "restart":
            manager.restart()
        
        elif args.command == "process":
            asyncio.run(process_documents_cli(args))
        
        elif args.command == "health":
            asyncio.run(manager.health_check())
    
    except KeyboardInterrupt:
        manager.logger.info("\nShutdown requested")
        manager.stop()
        sys.exit(0)
    
    except Exception as e:
        manager.logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
