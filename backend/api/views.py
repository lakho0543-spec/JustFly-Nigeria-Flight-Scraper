import json
import time
import logging
from django.http import StreamingHttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework.views import APIView
from rest_framework.response import Response
from scrapers.scraper_controller import AirlineScraperController
from scrapers.constants import AIRLINES_CONFIG, CITIES

logger = logging.getLogger(__name__)

class HealthCheckView(APIView):
    def get(self, request):
        return Response({
            'status': 'healthy', 
            'time': time.strftime('%Y-%m-%d %H:%M:%S'),
            'version': '1.0.0'
        })

class AirlineListView(APIView):
    def get(self, request):
        return Response(AIRLINES_CONFIG)

class RouteListView(APIView):
    def get(self, request):
        return Response(CITIES)

class ScheduleView(APIView):
    def get(self, request):
        from scrapers.route_database import ROUTE_SCHEDULE
        return Response(ROUTE_SCHEDULE)

@method_decorator(csrf_exempt, name='dispatch')
class StreamSearchView(APIView):
    """REAL streaming search view that uses actual scrapers"""
    
    def get(self, request):
        try:
            logger.info("="*50)
            logger.info("REAL STREAM SEARCH STARTED")
            logger.info(f"Query params: {dict(request.GET)}")
            logger.info("="*50)
            
            # Extract search parameters
            search_params = self._extract_params(request)
            
            # Get airlines to search
            airlines_param = request.GET.get('airlines', '')
            if '%2C' in airlines_param:
                airlines_param = airlines_param.replace('%2C', ',')
            airline_keys = airlines_param.split(',') if airlines_param else None
            
            # Create streaming response
            response = StreamingHttpResponse(
                self._stream_results(search_params, airline_keys),
                content_type='text/event-stream'
            )
            
            # Add headers
            response['Cache-Control'] = 'no-cache'
            response['X-Accel-Buffering'] = 'no'
            response['Access-Control-Allow-Origin'] = request.headers.get('Origin', 'http://localhost:3000')
            response['Access-Control-Allow-Credentials'] = 'true'
            
            return response
            
        except Exception as e:
            logger.error(f"Stream search error: {e}")
            import traceback
            traceback.print_exc()
            return Response({'error': str(e)}, status=500)
    
    def _extract_params(self, request):
        """Extract and validate search parameters"""
        from_city = request.GET.get('from', '')
        to_city = request.GET.get('to', '')
        dep_date = request.GET.get('departure_date', '')
        ret_date = request.GET.get('return_date', '')
        trip_type = request.GET.get('trip_type', 'round-trip')
        
        # Clean URL encoding
        if '%20' in dep_date:
            dep_date = dep_date.replace('%20', ' ')
        if ret_date and '%20' in ret_date:
            ret_date = ret_date.replace('%20', ' ')
        
        # Clean city names
        if '(' in from_city:
            from_city = from_city.split('(')[0].strip()
        if '(' in to_city:
            to_city = to_city.split('(')[0].strip()
        
        return {
            'from': from_city,
            'to': to_city,
            'departure_date': dep_date,
            'return_date': ret_date if ret_date else None,
            'trip_type': trip_type,
            'passengers': {
                'adults': int(request.GET.get('adults', 1)),
                'children': int(request.GET.get('children', 0)),
                'infants': int(request.GET.get('infants', 0)),
            }
        }
    
    def _stream_results(self, search_params, airline_keys):
        """Stream real search results from scrapers"""
        
        # Send start event
        yield f"data: {json.dumps({'type': 'start', 'message': 'Search started'})}\n\n"
        
        try:
            # Initialize scraper controller
            controller = AirlineScraperController()
            
            # Perform real search
            for airline_key, result in controller.search_all(search_params, airline_keys):
                # Send result as soon as it's available
                data = {
                    'type': 'result',
                    'airline': airline_key,
                    'data': result
                }
                yield f"data: {json.dumps(data)}\n\n"
                time.sleep(0.1)  # Small delay to prevent overwhelming the client
                
        except Exception as e:
            logger.error(f"Error in stream: {e}")
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
        
        # Send complete event
        yield f"data: {json.dumps({'type': 'complete', 'message': 'Search complete'})}\n\n"
    
    def options(self, request, *args, **kwargs):
        """Handle preflight requests"""
        response = Response()
        response['Access-Control-Allow-Origin'] = request.headers.get('Origin', 'http://localhost:3000')
        response['Access-Control-Allow-Methods'] = 'GET, OPTIONS'
        response['Access-Control-Allow-Headers'] = 'Content-Type'
        response['Access-Control-Allow-Credentials'] = 'true'
        return response