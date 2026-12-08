import json
from decimal import Decimal
import boto3
from boto3.dynamodb.conditions import Key

table = boto3.resource('dynamodb', region_name='ap-south-1').Table('ExpoMachineData')
MACHINE = 'MC_XXXXXX'  # replace with your machine_id

def _json(o):
    return float(o) if isinstance(o, Decimal) else str(o)

def lambda_handler(event, context):
    path = event.get('rawPath', '/')
    if path.endswith('/data'):
        r = table.query(KeyConditionExpression=Key('machine_id').eq(MACHINE),
                        ScanIndexForward=False, Limit=30)
        items = [{'ts': i['ts'],
                  'machine_on': i['data'].get('Machine_On'),
                  'hmi_alarm': i['data'].get('HMI Alarm'),
                  'line_speed_hz': i['data'].get('Line_Speed_Hz'),
                  'proxy_count': i['data'].get('Proxy_Count')} for i in reversed(r['Items'])]
        return {'statusCode': 200, 'headers': {'Content-Type': 'application/json'},
                'body': json.dumps(items, default=_json)}
    return {'statusCode': 200, 'headers': {'Content-Type': 'text/html'}, 'body': '<h1>Dashboard</h1>'}
