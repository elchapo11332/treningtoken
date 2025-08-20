"""
API client for fetching trending token data from blast.fun
Handles HTTP requests, error handling, and data parsing
"""

import asyncio
import aiohttp
import logging
from typing import List, Dict, Optional, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class BlastFunAPIClient:
    """Client for interacting with blast.fun trending tokens API"""
    
    def __init__(self, config):
        self.config = config
        self.api_endpoint = config.API_ENDPOINT.rstrip('/')
        self.timeout = aiohttp.ClientTimeout(total=config.API_TIMEOUT)
        self.max_retries = config.MAX_RETRIES
        self.session: Optional[aiohttp.ClientSession] = None
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(timeout=self.timeout)
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def _ensure_session(self):
        """Ensure session is available"""
        if not self.session or self.session.closed:
            self.session = aiohttp.ClientSession(timeout=self.timeout)
    
    async def _make_request(self, endpoint: str) -> Optional[Dict[str, Any]]:
        """Make HTTP request with retry logic"""
        await self._ensure_session()
        
        url = f"{self.api_endpoint}/{endpoint.lstrip('/')}"
        
        for attempt in range(self.max_retries):
            try:
                logger.info(f"Making API request to: {url} (attempt {attempt + 1})")
                
                if self.session:
                    async with self.session.get(url) as response:
                        if response.status == 200:
                            data = await response.json()
                            logger.info(f"API request successful: {response.status}")
                            return data
                        else:
                            logger.warning(f"API request failed with status: {response.status}")
                        
            except asyncio.TimeoutError:
                logger.warning(f"API request timeout (attempt {attempt + 1})")
            except aiohttp.ClientError as e:
                logger.warning(f"API request error: {e} (attempt {attempt + 1})")
            except Exception as e:
                logger.error(f"Unexpected error during API request: {e}")
                
            if attempt < self.max_retries - 1:
                await asyncio.sleep(2 ** attempt)  # Exponential backoff
                
        logger.error(f"All {self.max_retries} API request attempts failed")
        return None
    
    async def _make_request_full_url(self, full_url: str) -> Optional[Dict[str, Any]]:
        """Make HTTP request to a full URL with retry logic"""
        await self._ensure_session()
        
        for attempt in range(self.max_retries):
            try:
                logger.info(f"Making API request to: {full_url} (attempt {attempt + 1})")
                
                if self.session:
                    async with self.session.get(full_url) as response:
                        if response.status == 200:
                            data = await response.json()
                            logger.info(f"API request successful: {response.status}")
                            return data
                        else:
                            logger.warning(f"API request failed with status: {response.status}")
                        
            except asyncio.TimeoutError:
                logger.warning(f"API request timeout (attempt {attempt + 1})")
            except aiohttp.ClientError as e:
                logger.warning(f"API request error: {e} (attempt {attempt + 1})")
            except Exception as e:
                logger.error(f"Unexpected error during API request: {e}")
                
            if attempt < self.max_retries - 1:
                await asyncio.sleep(2 ** attempt)  # Exponential backoff
                
        logger.error(f"All {self.max_retries} API request attempts failed for {full_url}")
        return None
    
    async def get_trending_tokens(self) -> List[Dict[str, Any]]:
        """Fetch trending tokens from both graduating and graduated endpoints"""
        try:
            all_tokens = []
            
            # Fetch graduating tokens (high bonding curve progress)
            logger.info("Fetching graduating tokens...")
            graduating_data = await self._make_request_full_url(self.config.GRADUATING_ENDPOINT)
            if graduating_data and isinstance(graduating_data, dict) and 'pools' in graduating_data:
                graduating_tokens = graduating_data['pools']
                logger.info(f"Found {len(graduating_tokens)} graduating tokens")
                all_tokens.extend(graduating_tokens)
            
            # Fetch graduated tokens (recently traded)
            logger.info("Fetching graduated tokens...")
            graduated_data = await self._make_request_full_url(self.config.GRADUATED_ENDPOINT)
            if graduated_data and isinstance(graduated_data, dict) and 'pools' in graduated_data:
                graduated_tokens = graduated_data['pools']
                logger.info(f"Found {len(graduated_tokens)} graduated tokens")
                all_tokens.extend(graduated_tokens)
            
            if not all_tokens:
                logger.error("No tokens received from either API endpoint")
                return []
            
            # Remove duplicates based on poolId
            seen_pools = set()
            unique_tokens = []
            for token in all_tokens:
                pool_id = token.get('poolId')
                if pool_id and pool_id not in seen_pools:
                    seen_pools.add(pool_id)
                    unique_tokens.append(token)
            
            # Validate and process tokens
            processed_tokens = []
            for token in unique_tokens:
                if isinstance(token, dict) and self._validate_token_data(token):
                    processed_token = self._process_token_data(token)
                    processed_tokens.append(processed_token)
            
            # Sort by graduation progress and market cap for best tokens first
            processed_tokens.sort(key=lambda x: (
                x.get('graduation_progress', 0),
                x.get('market_cap', 0)
            ), reverse=True)
            
            logger.info(f"Successfully processed {len(processed_tokens)} unique tokens")
            return processed_tokens
            
        except Exception as e:
            logger.error(f"Error fetching trending tokens: {e}", exc_info=True)
            return []
    
    async def get_bonding_curve_tokens(self) -> List[Dict[str, Any]]:
        """Fetch top 2 bonding curve tokens for separate display"""
        try:
            logger.info("Fetching bonding curve tokens...")
            bonding_data = await self._make_request_full_url(self.config.BONDING_CURVE_ENDPOINT)
            
            if not bonding_data or not isinstance(bonding_data, dict) or 'pools' not in bonding_data:
                logger.error("No bonding curve data received from API endpoint")
                return []
            
            bonding_tokens = bonding_data['pools'][:2]  # Only get top 2
            logger.info(f"Found {len(bonding_tokens)} bonding curve tokens")
            
            # Process bonding curve tokens
            processed_tokens = []
            for token in bonding_tokens:
                if isinstance(token, dict) and self._validate_token_data(token):
                    processed_token = self._process_token_data(token)
                    processed_tokens.append(processed_token)
            
            logger.info(f"Successfully processed {len(processed_tokens)} bonding curve tokens")
            return processed_tokens
            
        except Exception as e:
            logger.error(f"Error fetching bonding curve tokens: {e}", exc_info=True)
            return []
    
    def _validate_token_data(self, token: Dict[str, Any]) -> bool:
        """Validate token data structure for blast.fun API format"""
        # Check for blast.fun API structure
        if not isinstance(token, dict):
            return False
            
        # Check for required fields from the actual API structure
        has_basic_info = (
            token.get('poolId') and 
            token.get('coinType') and
            (token.get('coinMetadata') or token.get('metadata'))
        )
        
        # Must have market data
        has_market_data = bool(token.get('marketData'))
        
        if not has_basic_info:
            logger.warning(f"Token missing required basic fields - poolId: {bool(token.get('poolId'))}, coinType: {bool(token.get('coinType'))}, metadata: {bool(token.get('coinMetadata') or token.get('metadata'))}")
            return False
            
        return True
    
    def _process_token_data(self, token: Dict[str, Any]) -> Dict[str, Any]:
        """Process and normalize token data for blast.fun API format"""
        # Extract data from the actual API structure
        coin_metadata = token.get('coinMetadata', {}) or token.get('metadata', {})
        market_data = token.get('marketData', {})
        creator_data = token.get('creatorData', {})
        
        # Basic token info
        name = coin_metadata.get('name', 'Unknown')
        symbol = coin_metadata.get('symbol', 'N/A')
        description = coin_metadata.get('description', '')
        image_url = coin_metadata.get('imageUrl', '')
        
        # Market data from API
        current_price = market_data.get('coinPrice', 0)
        price_1d_ago = market_data.get('price1DayAgo', 0)
        market_cap = market_data.get('marketCap', 0)
        total_liquidity = market_data.get('totalLiquidityUsd', 0)
        volume_24h = market_data.get('coin24hTradeVolumeUsd', 0)
        trade_count_24h = market_data.get('coin24hTradeCount', 0)
        holders_count = market_data.get('holdersCount', 0)
        
        # Pool data for bonding curve
        coin_balance = float(token.get('coinBalance', 0))
        quote_balance = float(token.get('quoteBalance', 0))
        bonding_curve = token.get('bondingCurve', 0)
        price_change_24h = 0
        if price_1d_ago and price_1d_ago > 0:
            price_change_24h = ((current_price - price_1d_ago) / price_1d_ago) * 100
        
        # Calculate graduation progress based on market cap
        # Blast.fun uses $420,000 as graduation threshold
        graduation_threshold = 420000  # $420K threshold for blast.fun
        graduation_progress = min(100.0, (market_cap / graduation_threshold) * 100) if market_cap else 0
        
        # Check if migrated (graduated)
        is_graduated = token.get('migrated', False) or graduation_progress >= 100
        
        processed = {
            'address': token.get('poolId', ''),
            'poolId': token.get('poolId', ''),  # Add poolId for clickable links
            'pool_id': token.get('poolId', ''),  # Alternative field name for formatter
            'name': name,
            'symbol': symbol,
            'price': current_price,
            'market_cap': market_cap,
            'volume_24h': market_data.get('coin24hTradeVolumeUsd', 0),
            'price_change_24h': price_change_24h,
            'graduation_progress': graduation_progress,
            'is_graduated': is_graduated,
            'creation_time': token.get('createdAt'),
            'liquidity': market_data.get('totalLiquidityUsd', 0),
            'holders_count': market_data.get('holdersCount', 0),
            'trade_count_24h': market_data.get('coin24hTradeCount', 0),
            'creator_twitter': creator_data.get('twitterHandle', ''),
            'creator_followers': creator_data.get('followers', ''),
            'creator_address': token.get('creatorAddress', ''),
            'image_url': image_url,
            'description': description,
            'coin_type': token.get('coinType', ''),
            'can_migrate': token.get('canMigrate', False),
            'nsfw': token.get('nsfw', False),
            'raw_data': token  # Keep original data for debugging
        }
        
        return processed
    
    def _get_field(self, data: Dict[str, Any], field_names: List[str]) -> Any:
        """Get field value from multiple possible field names"""
        for field_name in field_names:
            if field_name in data and data[field_name] is not None:
                return data[field_name]
        return None
    
    def _get_numeric_field(self, data: Dict[str, Any], field_names: List[str]) -> Optional[float]:
        """Get numeric field value with type conversion"""
        value = self._get_field(data, field_names)
        if value is None:
            return None
            
        try:
            return float(value)
        except (ValueError, TypeError):
            return None
    
    def _calculate_graduation_progress(self, token: Dict[str, Any]) -> Optional[float]:
        """Calculate bonding curve graduation progress"""
        # Try to get progress directly
        progress = self._get_numeric_field(token, ['progress', 'graduation_progress', 'bonding_curve_progress'])
        if progress is not None:
            return min(100.0, max(0.0, progress))
        
        # Calculate from market cap if available
        market_cap = self._get_numeric_field(token, ['market_cap', 'marketCap', 'mcap'])
        if market_cap:
            # Blast.fun graduation threshold is $420,000
            graduation_threshold = 420000
            progress = (market_cap / graduation_threshold) * 100
            return min(100.0, max(0.0, progress))
        
        # Calculate from tokens if available
        tokens_remaining = self._get_numeric_field(token, ['tokens_remaining', 'left_tokens'])
        if tokens_remaining is not None:
            initial_tokens = 800000000  # 800M tokens in bonding curve
            progress = 100 - ((tokens_remaining * 100) / initial_tokens)
            return min(100.0, max(0.0, progress))
        
        return None
    
    async def close(self):
        """Close the HTTP session"""
        if self.session and not self.session.closed:
            await self.session.close()
