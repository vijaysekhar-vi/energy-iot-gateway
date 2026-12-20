$THING_NAME = "home-gateway-001"
$POLICY_NAME = "HomeEnergyGatewayPolicy"
$CLIENT_ID = "home-gateway-001"
$MQTT_TOPIC = "energy/home001/tv001/telemetry"
$REGION = "ap-south-1"

$ACCOUNT_ID = aws sts get-caller-identity --query Account --output text