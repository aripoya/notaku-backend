import boto3
from botocore.exceptions import ClientError
from PIL import Image
import io
import base64
import uuid
from typing import Optional, Tuple
from ..config import settings


class S3Storage:
    def __init__(self):
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.S3_REGION,
            endpoint_url=settings.S3_ENDPOINT_URL  # For MinIO
        )
        self.bucket = settings.S3_BUCKET
    
    def process_image(self, base64_image: str, max_width: int = 1920, quality: int = 85) -> Tuple[bytes, str]:
        """
        Process base64 image: decode, resize, compress
        Returns: (image_bytes, content_type)
        """
        # Remove data URI prefix if present
        if ',' in base64_image:
            base64_image = base64_image.split(',', 1)[1]
        
        # Decode base64
        image_bytes = base64.b64decode(base64_image)
        image = Image.open(io.BytesIO(image_bytes))
        
        # Convert to RGB if necessary
        if image.mode in ('RGBA', 'LA', 'P'):
            rgb_image = Image.new('RGB', image.size, (255, 255, 255))
            rgb_image.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
            image = rgb_image
        
        # Resize if too large
        if image.width > max_width:
            ratio = max_width / image.width
            new_height = int(image.height * ratio)
            image = image.resize((max_width, new_height), Image.Resampling.LANCZOS)
        
        # Compress and save to bytes
        output = io.BytesIO()
        image.save(output, format='JPEG', quality=quality, optimize=True)
        processed_bytes = output.getvalue()
        
        return processed_bytes, 'image/jpeg'
    
    def upload_receipt_image(self, user_id: str, receipt_id: str, base64_image: str) -> Tuple[str, str]:
        """
        Upload receipt image to S3/MinIO
        Returns: (image_path, public_url)
        """
        # Process image
        image_bytes, content_type = self.process_image(base64_image)
        
        # Generate path
        image_path = f"receipts/{user_id}/{receipt_id}.jpg"
        
        try:
            # Upload to S3
            self.s3_client.put_object(
                Bucket=self.bucket,
                Key=image_path,
                Body=image_bytes,
                ContentType=content_type,
                ACL='public-read'  # Make publicly accessible
            )
            
            # Generate public URL
            if settings.S3_ENDPOINT_URL:
                # MinIO or custom endpoint
                public_url = f"{settings.S3_ENDPOINT_URL}/{self.bucket}/{image_path}"
            else:
                # AWS S3
                public_url = f"https://{self.bucket}.s3.{settings.S3_REGION}.amazonaws.com/{image_path}"
            
            return image_path, public_url
            
        except ClientError as e:
            raise Exception(f"Failed to upload image: {str(e)}")
    
    def delete_receipt_image(self, image_path: str) -> bool:
        """Delete receipt image from S3/MinIO"""
        try:
            self.s3_client.delete_object(
                Bucket=self.bucket,
                Key=image_path
            )
            return True
        except ClientError as e:
            print(f"Failed to delete image: {str(e)}")
            return False
    
    def create_thumbnail(self, user_id: str, receipt_id: str, base64_image: str, size: int = 300) -> Tuple[str, str]:
        """
        Create and upload thumbnail
        Returns: (thumbnail_path, thumbnail_url)
        """
        # Decode and process
        if ',' in base64_image:
            base64_image = base64_image.split(',', 1)[1]
        
        image_bytes = base64.b64decode(base64_image)
        image = Image.open(io.BytesIO(image_bytes))
        
        # Create thumbnail
        image.thumbnail((size, size), Image.Resampling.LANCZOS)
        
        # Save to bytes
        output = io.BytesIO()
        image.save(output, format='JPEG', quality=80)
        thumbnail_bytes = output.getvalue()
        
        # Generate path
        thumbnail_path = f"receipts/{user_id}/thumbnails/{receipt_id}_thumb.jpg"
        
        try:
            # Upload
            self.s3_client.put_object(
                Bucket=self.bucket,
                Key=thumbnail_path,
                Body=thumbnail_bytes,
                ContentType='image/jpeg',
                ACL='public-read'
            )
            
            # Generate URL
            if settings.S3_ENDPOINT_URL:
                thumbnail_url = f"{settings.S3_ENDPOINT_URL}/{self.bucket}/{thumbnail_path}"
            else:
                thumbnail_url = f"https://{self.bucket}.s3.{settings.S3_REGION}.amazonaws.com/{thumbnail_path}"
            
            return thumbnail_path, thumbnail_url
            
        except ClientError as e:
            raise Exception(f"Failed to upload thumbnail: {str(e)}")


# Global instance
storage = S3Storage()
