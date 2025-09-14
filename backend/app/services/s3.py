import boto3
from typing import Dict
import os

class S3Service:
    """Service for interacting with S3-compatible storage."""

    def __init__(self):
        """Initialize the S3 client."""
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=os.environ.get('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=os.environ.get('AWS_SECRET_ACCESS_KEY'),
            region_name=os.environ.get('AWS_REGION', 'us-east-1')
        )
        self.bucket_name = os.environ.get('S3_BUCKET_NAME', 'legalease-documents')

    def generate_presigned_url(self, key: str, expiration: int = 3600) -> Dict:
        """Generate a presigned URL for uploading a file."""
        try:
            url = self.s3_client.generate_presigned_post(
                self.bucket_name,
                key,
                ExpiresIn=expiration
            )
            return url
        except Exception as e:
            raise Exception(f"Failed to generate presigned URL: {str(e)}")

    def upload_file(self, file_path: str, key: str) -> bool:
        """Upload a file to S3."""
        try:
            self.s3_client.upload_file(file_path, self.bucket_name, key)
            return True
        except Exception as e:
            raise Exception(f"Failed to upload file: {str(e)}")

    def download_file(self, key: str, file_path: str) -> bool:
        """Download a file from S3."""
        try:
            self.s3_client.download_file(self.bucket_name, key, file_path)
            return True
        except Exception as e:
            raise Exception(f"Failed to download file: {str(e)}")
