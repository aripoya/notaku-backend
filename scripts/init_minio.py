#!/usr/bin/env python3
"""
Initialize MinIO bucket for Notaku receipts storage
Run this script after starting MinIO for the first time
"""

import boto3
from botocore.exceptions import ClientError
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def init_minio_bucket():
    """Create MinIO bucket if it doesn't exist"""
    
    # Configuration from environment
    endpoint_url = os.getenv('S3_ENDPOINT_URL', 'http://localhost:9000')
    access_key = os.getenv('AWS_ACCESS_KEY_ID', 'minioadmin')
    secret_key = os.getenv('AWS_SECRET_ACCESS_KEY', 'minioadmin')
    bucket_name = os.getenv('S3_BUCKET', 'notaku-receipts')
    
    print(f"🔧 Initializing MinIO bucket: {bucket_name}")
    print(f"📡 Endpoint: {endpoint_url}")
    
    # Create S3 client
    s3_client = boto3.client(
        's3',
        endpoint_url=endpoint_url,
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        region_name='us-east-1'
    )
    
    try:
        # Check if bucket exists
        s3_client.head_bucket(Bucket=bucket_name)
        print(f"✅ Bucket '{bucket_name}' already exists")
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        
        if error_code == '404':
            # Bucket doesn't exist, create it
            print(f"📦 Creating bucket '{bucket_name}'...")
            try:
                s3_client.create_bucket(Bucket=bucket_name)
                print(f"✅ Bucket '{bucket_name}' created successfully")
                
                # Set bucket policy to allow public read
                bucket_policy = {
                    "Version": "2012-10-17",
                    "Statement": [
                        {
                            "Sid": "PublicRead",
                            "Effect": "Allow",
                            "Principal": "*",
                            "Action": ["s3:GetObject"],
                            "Resource": [f"arn:aws:s3:::{bucket_name}/*"]
                        }
                    ]
                }
                
                import json
                s3_client.put_bucket_policy(
                    Bucket=bucket_name,
                    Policy=json.dumps(bucket_policy)
                )
                print(f"✅ Bucket policy set for public read access")
                
            except ClientError as create_error:
                print(f"❌ Error creating bucket: {create_error}")
                return False
        else:
            print(f"❌ Error checking bucket: {e}")
            return False
    
    # Create folder structure
    folders = [
        'receipts/',
        'receipts/thumbnails/'
    ]
    
    print(f"📁 Creating folder structure...")
    for folder in folders:
        try:
            s3_client.put_object(
                Bucket=bucket_name,
                Key=folder,
                Body=b''
            )
            print(f"  ✓ Created: {folder}")
        except ClientError as e:
            print(f"  ⚠️  Warning: Could not create {folder}: {e}")
    
    print("\n🎉 MinIO initialization complete!")
    print(f"🌐 MinIO Console: http://localhost:9001")
    print(f"📦 Bucket: {bucket_name}")
    print(f"🔑 Access Key: {access_key}")
    
    return True


if __name__ == "__main__":
    success = init_minio_bucket()
    exit(0 if success else 1)
