import boto3
from botocore.exceptions import ClientError

s3 = boto3.client('s3', region_name='eu-north-1')
ec2 = boto3.client('ec2', region_name='eu-north-1')

print("--- STARTING MASTER SECURITY AUDIT ---")

# ==========================================
# 1. THE S3 CHECK (Public Buckets)
# ==========================================
print("\n[1] Checking S3 Buckets...")
try:
    buckets = s3.list_buckets()['Buckets']
    for b in buckets:
        name = b['Name']
        
        try:
            # Try to get the security block
            response = s3.get_public_access_block(Bucket=name)
            config = response['PublicAccessBlockConfiguration']
            
            # Check each setting individually (Readable)
            if config.get('BlockPublicAcls') == True:
                print(f" {name} is SECURE.")
            else:
                print(f"  WARNING: {name} is missing BlockPublicAcls!")
                
        except ClientError as e:
            # If the block doesn't exist at all, AWS throws this error
            if e.response['Error']['Code'] == 'NoSuchPublicAccessBlockConfiguration':
                print(f"   CRITICAL: {name} has NO public access block!")
            else:
                print(f"  Error checking {name}: {e}")

except Exception as e:
    print(f"Error listing buckets: {e}")


# ==========================================
# 2. THE SECURITY GROUP CHECK (Port 22)
# ==========================================
print("\n[2] Checking Security Groups for Open SSH (Port 22)...")
try:
    groups = ec2.describe_security_groups()['SecurityGroups']
    
    for sg in groups:
        sg_id = sg['GroupId']
        sg_name = sg.get('GroupName', 'Unknown')
        
        # Look at the inbound rules
        for rule in sg.get('IpPermissions', []):
            from_port = rule.get('FromPort')
            
            # If the port is 22
            if from_port == 22:
                # Check if it's open to the world
                for ip_range in rule.get('IpRanges', []):
                    if ip_range.get('CidrIp') == '0.0.0.0/0':
                        print(f"  WARNING: {sg_name} ({sg_id}) has Port 22 open to the world!")

except Exception as e:
    print(f"Error checking Security Groups: {e}")


# ==========================================
# 3. THE COST CHECK (Stopped Instances)
# ==========================================
print("\n[3] Checking for Stopped EC2 Instances...")
try:
    # Use the Filter so AWS only sends us stopped servers
    response = ec2.describe_instances(
        Filters=[{'Name': 'instance-state-name', 'Values': ['stopped']}]
    )
    
    for reservation in response['Reservations']:
        for instance in reservation['Instances']:
            inst_id = instance['InstanceId']
            inst_type = instance.get('InstanceType', 'Unknown')
            print(f"  STOPPED: {inst_id} ({inst_type}) - You are paying for its hard drive!")

except Exception as e:
    print(f"Error checking instances: {e}")

print("\n--- AUDIT COMPLETE ---")
