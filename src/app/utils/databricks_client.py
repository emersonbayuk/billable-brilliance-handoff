# utils/databricks_client.py - Databricks Connection and Client Management

import os
import logging
from typing import Optional, Dict, Any

try:
    from databricks.vector_search.client import VectorSearchClient
    from databricks.sdk import WorkspaceClient
    from databricks.sdk.core import Config
    DATABRICKS_AVAILABLE = True
except ImportError as e:
    logging.error(f"Databricks dependencies not available: {e}")
    DATABRICKS_AVAILABLE = False

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabricksClientManager:
    """
    Manages Databricks connections and clients for the Flask application
    """
    
    def __init__(self):
        self.vs_client = None
        self.workspace_client = None
        self._initialized = False
        self._config = None
        
    def initialize(self) -> bool:
        """
        Initialize Databricks clients with authentication
        Returns True if successful, False otherwise
        """
        if not DATABRICKS_AVAILABLE:
            logger.error("Databricks dependencies not available")
            return False
            
        try:
            # Get credentials from environment variables
            host = os.getenv('DATABRICKS_HOST')
            client_id = os.getenv('DATABRICKS_CLIENT_ID') or os.getenv('CLIENT_ID')
            client_secret = os.getenv('DATABRICKS_CLIENT_SECRET') or os.getenv('CLIENT_SECRET')
            
            if not all([host, client_id, client_secret]):
                logger.error("Missing required environment variables:")
                logger.error(f"- DATABRICKS_HOST: {'✅' if host else '❌'}")
                logger.error(f"- CLIENT_ID: {'✅' if client_id else '❌'}")
                logger.error(f"- CLIENT_SECRET: {'✅' if client_secret else '❌'}")
                return False
            
            # Ensure host has proper format
            if not host.startswith('https://'):
                host = f"https://{host}"
            
            # Create configuration
            self._config = Config(
                host=host,
                client_id=client_id,
                client_secret=client_secret
            )
            
            # Initialize Vector Search client
            self.vs_client = VectorSearchClient(
                workspace_url=host,
                service_principal_client_id=client_id,
                service_principal_client_secret=client_secret
            )
            
            # Initialize Workspace client
            self.workspace_client = WorkspaceClient(config=self._config)
            
            # Test the connection
            try:
                current_user = self.workspace_client.current_user.me()
                logger.info(f"✅ Databricks authentication successful - Connected as: {current_user.user_name}")
            except Exception as auth_test_error:
                logger.error(f"❌ Authentication test failed: {auth_test_error}")
                return False
            
            self._initialized = True
            logger.info("✅ Databricks clients initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize Databricks clients: {str(e)}")
            return False
    
    def is_initialized(self) -> bool:
        """Check if clients are initialized and ready"""
        return self._initialized and self.vs_client is not None and self.workspace_client is not None
    
    def get_vector_search_client(self) -> Optional[VectorSearchClient]:
        """Get the Vector Search client"""
        if not self.is_initialized():
            logger.warning("Vector Search client not initialized")
            return None
        return self.vs_client
    
    def get_workspace_client(self) -> Optional[WorkspaceClient]:
        """Get the Workspace client"""
        if not self.is_initialized():
            logger.warning("Workspace client not initialized")
            return None
        return self.workspace_client
    
    def get_warehouse_id(self) -> Optional[str]:
        """Get the SQL warehouse ID from environment variables"""
        # Try multiple possible environment variable names
        return (os.getenv('DATABRICKS_WAREHOUSE_ID') or 
                os.getenv('WAREHOUSE_ID') or
                os.getenv('SQL_WAREHOUSE_ID'))
    
    def test_connection(self) -> Dict[str, Any]:
        """
        Test the Databricks connection and return status information
        """
        if not DATABRICKS_AVAILABLE:
            return {
                'status': 'error',
                'message': 'Databricks dependencies not available',
                'details': 'Install required packages: databricks-vectorsearch, databricks-sdk'
            }
        
        if not self.is_initialized():
            init_success = self.initialize()
            if not init_success:
                return {
                    'status': 'error',
                    'message': 'Failed to initialize Databricks clients',
                    'details': 'Check environment variables and authentication'
                }
        
        try:
            # Test workspace connection
            current_user = self.workspace_client.current_user.me()
            
            # Test warehouse connection
            warehouse_id = self.get_warehouse_id()
            if warehouse_id:
                warehouse_status = "configured"
                logger.info(f"✅ SQL Warehouse configured: {warehouse_id}")
            else:
                warehouse_status = "not configured"
                logger.warning("⚠️  SQL Warehouse ID not found in environment variables")
                logger.info("Checked: DATABRICKS_WAREHOUSE_ID, WAREHOUSE_ID, SQL_WAREHOUSE_ID")
            
            return {
                'status': 'success',
                'message': 'Databricks connection successful',
                'details': {
                    'user': current_user.user_name,
                    'workspace_url': self._config.host if self._config else None,
                    'warehouse_id': warehouse_id,
                    'warehouse_status': warehouse_status,
                    'vector_search_available': self.vs_client is not None
                }
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': 'Connection test failed',
                'details': str(e)
            }

# Global client manager instance
databricks_manager = DatabricksClientManager()

def get_databricks_manager() -> DatabricksClientManager:
    """
    Get the global Databricks client manager instance
    """
    return databricks_manager

def initialize_databricks() -> bool:
    """
    Initialize Databricks clients - call this when the Flask app starts
    """
    return databricks_manager.initialize()

def get_vector_search_client() -> Optional[VectorSearchClient]:
    """
    Convenience function to get Vector Search client
    """
    return databricks_manager.get_vector_search_client()

def get_workspace_client() -> Optional[WorkspaceClient]:
    """
    Convenience function to get Workspace client
    """
    return databricks_manager.get_workspace_client()

def get_warehouse_id() -> Optional[str]:
    """
    Convenience function to get SQL warehouse ID
    """
    return databricks_manager.get_warehouse_id()

def test_databricks_connection() -> Dict[str, Any]:
    """
    Convenience function to test Databricks connection
    """
    return databricks_manager.test_connection()

# Catalog/schema and Vector Search configuration — all overridable via env vars
# so the app is portable across catalogs/schemas/workspaces.
_CATALOG = os.getenv('DATABRICKS_CATALOG', 'financial_services')
_SCHEMA = os.getenv('DATABRICKS_SCHEMA', 'billable_brilliance')
_CATALOG_SCHEMA = f"{_CATALOG}.{_SCHEMA}"

TABLE_CONFIG = {
    'rfp_extract_structured': f'{_CATALOG_SCHEMA}.rfp_extract_structured',
    'employees': f'{_CATALOG_SCHEMA}.employees'
}

VECTOR_SEARCH_CONFIG = {
    'endpoint_name': os.getenv('VS_ENDPOINT', 'one-env-shared-endpoint-0'),
    'employees_index': os.getenv('EMPLOYEES_VSI', f'{_CATALOG_SCHEMA}.employees_vsi'),
    'documents_index': os.getenv('DOCUMENTS_VSI', f'{_CATALOG_SCHEMA}.documents_vsi'),
}