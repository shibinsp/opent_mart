import { useState, useCallback } from 'react';
import { cn } from '@utils/cn';
import { Badge } from '@components/common/Badge';
import { Button } from '@components/common/Button';
import {
  Upload,
  FileText,
  CheckCircle,
  XCircle,
  Clock,
  AlertCircle,
  X,
  FileImage,
  File,
  ChevronRight,
  Eye,
  Trash2,
} from 'lucide-react';

type DocumentType = 'business_license' | 'identity_proof' | 'address_proof' | 'fssai_license' | 'gst_certificate';
type DocumentStatus = 'pending' | 'verified' | 'rejected';

interface KYCDocument {
  id: string;
  type: DocumentType;
  name: string;
  file_url: string;
  status: DocumentStatus;
  uploaded_at: string;
  verified_at?: string;
  rejection_reason?: string;
  file_size?: number;
  file_type?: string;
}

interface KYCUploadProps {
  documents: KYCDocument[];
  onUpload: (type: DocumentType, file: File) => void;
  onDelete: (documentId: string) => void;
  onView: (document: KYCDocument) => void;
  maxFileSize?: number; // in MB
  allowedTypes?: string[];
}

const documentTypes: { id: DocumentType; label: string; description: string; required: boolean }[] = [
  {
    id: 'business_license',
    label: 'Business License',
    description: 'Shop and Establishment License or Trade License',
    required: true,
  },
  {
    id: 'identity_proof',
    label: 'Identity Proof',
    description: 'Aadhaar Card, PAN Card, or Passport',
    required: true,
  },
  {
    id: 'address_proof',
    label: 'Address Proof',
    description: 'Utility Bill, Rent Agreement, or Property Document',
    required: true,
  },
  {
    id: 'fssai_license',
    label: 'FSSAI License',
    description: 'Food Safety and Standards Authority License (for food vendors)',
    required: false,
  },
  {
    id: 'gst_certificate',
    label: 'GST Certificate',
    description: 'GST Registration Certificate (if applicable)',
    required: false,
  },
];

const statusConfig: Record<DocumentStatus, { label: string; variant: 'default' | 'primary' | 'success' | 'warning' | 'danger'; icon: React.ElementType }> = {
  pending: { label: 'Pending Verification', variant: 'warning', icon: Clock },
  verified: { label: 'Verified', variant: 'success', icon: CheckCircle },
  rejected: { label: 'Rejected', variant: 'danger', icon: XCircle },
};

function DocumentCard({
  document,
  onDelete,
  onView,
}: {
  document: KYCDocument;
  onDelete: () => void;
  onView: () => void;
}) {
  const status = statusConfig[document.status];
  const StatusIcon = status.icon;

  const formatFileSize = (bytes?: number) => {
    if (!bytes) return '';
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  const isImage = document.file_type?.startsWith('image/');

  return (
    <div
      className={cn(
        'rounded-xl border p-4 transition-all',
        document.status === 'verified' && 'border-success-200 bg-success-50/30',
        document.status === 'rejected' && 'border-danger-200 bg-danger-50/30',
        document.status === 'pending' && 'border-warning-200 bg-warning-50/30'
      )}
    >
      <div className="flex items-start gap-4">
        <div
          className={cn(
            'flex h-12 w-12 flex-shrink-0 items-center justify-center rounded-lg',
            isImage ? 'bg-purple-100' : 'bg-blue-100'
          )}
        >
          {isImage ? (
            <FileImage className="h-6 w-6 text-purple-600" />
          ) : (
            <File className="h-6 w-6 text-blue-600" />
          )}
        </div>

        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2">
            <h4 className="truncate font-medium text-gray-900">{document.name}</h4>
            <Badge variant={status.variant} size="sm">
              <StatusIcon className="mr-1 h-3 w-3" />
              {status.label}
            </Badge>
          </div>

          <div className="mt-1 flex items-center gap-3 text-xs text-gray-500">
            <span>{formatFileSize(document.file_size)}</span>
            <span>•</span>
            <span>Uploaded {new Date(document.uploaded_at).toLocaleDateString()}</span>
          </div>

          {document.status === 'rejected' && document.rejection_reason && (
            <div className="mt-2 rounded-lg bg-danger-100 p-2">
              <p className="text-xs text-danger-700">
                <span className="font-medium">Reason:</span> {document.rejection_reason}
              </p>
            </div>
          )}

          {document.status === 'verified' && document.verified_at && (
            <p className="mt-1 text-xs text-success-600">
              Verified on {new Date(document.verified_at).toLocaleDateString()}
            </p>
          )}
        </div>

        <div className="flex items-center gap-1">
          <button
            onClick={onView}
            className="rounded-lg p-2 text-gray-400 hover:bg-gray-100 hover:text-gray-600"
            title="View"
          >
            <Eye className="h-4 w-4" />
          </button>
          <button
            onClick={onDelete}
            className="rounded-lg p-2 text-gray-400 hover:bg-red-50 hover:text-red-600"
            title="Delete"
          >
            <Trash2 className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  );
}

function UploadZone({
  documentType,
  onUpload,
  existingDocument,
  isUploading,
  uploadProgress,
}: {
  documentType: (typeof documentTypes)[0];
  onUpload: (file: File) => void;
  existingDocument?: KYCDocument;
  isUploading: boolean;
  uploadProgress: number;
}) {
  const [isDragging, setIsDragging] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  }, []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);

    const file = e.dataTransfer.files[0];
    if (file) {
      setSelectedFile(file);
    }
  }, []);

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setSelectedFile(file);
    }
  };

  const handleUpload = () => {
    if (selectedFile) {
      onUpload(selectedFile);
      setSelectedFile(null);
    }
  };

  if (existingDocument) {
    return null;
  }

  return (
    <div
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      className={cn(
        'rounded-xl border-2 border-dashed p-6 transition-all',
        isDragging
          ? 'border-primary-500 bg-primary-50'
          : 'border-gray-300 hover:border-gray-400',
        selectedFile && 'border-primary-500 bg-primary-50/50'
      )}
    >
      {!selectedFile ? (
        <div className="text-center">
          <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-gray-100">
            <Upload className="h-6 w-6 text-gray-600" />
          </div>
          <p className="mt-3 text-sm font-medium text-gray-900">
            Drop your file here, or{' '}
            <label className="cursor-pointer text-primary-600 hover:text-primary-700">
              browse
              <input
                type="file"
                accept=".pdf,.jpg,.jpeg,.png"
                onChange={handleFileSelect}
                className="hidden"
              />
            </label>
          </p>
          <p className="mt-1 text-xs text-gray-500">PDF, JPG, or PNG up to 10MB</p>
        </div>
      ) : (
        <div className="space-y-4">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary-100">
              <FileText className="h-5 w-5 text-primary-600" />
            </div>
            <div className="flex-1 min-w-0">
              <p className="truncate font-medium text-gray-900">{selectedFile.name}</p>
              <p className="text-xs text-gray-500">
                {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB
              </p>
            </div>
            <button
              onClick={() => setSelectedFile(null)}
              className="rounded-lg p-2 text-gray-400 hover:bg-gray-100 hover:text-gray-600"
            >
              <X className="h-4 w-4" />
            </button>
          </div>

          {isUploading ? (
            <div className="space-y-2">
              <div className="h-2 w-full rounded-full bg-gray-200">
                <div
                  className="h-2 rounded-full bg-primary-500 transition-all"
                  style={{ width: `${uploadProgress}%` }}
                />
              </div>
              <p className="text-center text-sm text-gray-600">
                Uploading... {uploadProgress}%
              </p>
            </div>
          ) : (
            <Button fullWidth onClick={handleUpload}>
              Upload Document
            </Button>
          )}
        </div>
      )}
    </div>
  );
}

export function KYCUpload({
  documents,
  onUpload,
  onDelete,
  onView,
  
}: KYCUploadProps) {
  const [, setSelectedType] = useState<DocumentType | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);

  const handleUpload = async (type: DocumentType, file: File) => {
    setIsUploading(true);
    setUploadProgress(0);

    // Simulate upload progress
    const interval = setInterval(() => {
      setUploadProgress((prev) => {
        if (prev >= 90) {
          clearInterval(interval);
          return prev;
        }
        return prev + 10;
      });
    }, 200);

    // Simulate upload completion
    setTimeout(() => {
      setUploadProgress(100);
      onUpload(type, file);
      setIsUploading(false);
      setSelectedType(null);
      clearInterval(interval);
    }, 2000);
  };

  const getDocumentByType = (type: DocumentType) => {
    return documents.find((d) => d.type === type);
  };

  const verifiedCount = documents.filter((d) => d.status === 'verified').length;
  const requiredCount = documentTypes.filter((d) => d.required).length;
  const progress = Math.min(100, (verifiedCount / requiredCount) * 100);

  return (
    <div className="space-y-6">
      {/* Progress Header */}
      <div className="rounded-xl bg-white p-6 shadow-sm ring-1 ring-gray-100">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold text-gray-900">KYC Verification</h2>
            <p className="mt-1 text-sm text-gray-500">
              Complete your KYC to start accepting orders
            </p>
          </div>
          <div className="text-right">
            <p className="text-2xl font-bold text-gray-900">
              {verifiedCount}/{requiredCount}
            </p>
            <p className="text-sm text-gray-500">Documents verified</p>
          </div>
        </div>

        {/* Progress Bar */}
        <div className="mt-4">
          <div className="h-2 w-full rounded-full bg-gray-200">
            <div
              className={cn(
                'h-2 rounded-full transition-all',
                progress === 100 ? 'bg-success-500' : 'bg-primary-500'
              )}
              style={{ width: `${progress}%` }}
            />
          </div>
          <p className="mt-2 text-sm text-gray-600">
            {progress === 100
              ? 'All required documents verified!'
              : `${Math.round(progress)}% complete - Upload remaining documents`}
          </p>
        </div>
      </div>

      {/* Document Types */}
      <div className="grid gap-4 lg:grid-cols-2">
        {documentTypes.map((docType) => {
          const existingDoc = getDocumentByType(docType.id);
          const isExpanded = selectedType === docType.id;

          return (
            <div
              key={docType.id}
              className={cn(
                'rounded-xl border bg-white p-5 transition-all',
                existingDoc?.status === 'verified' && 'border-success-200',
                existingDoc?.status === 'rejected' && 'border-danger-200',
                existingDoc?.status === 'pending' && 'border-warning-200',
                !existingDoc && 'border-gray-200'
              )}
            >
              <div className="flex items-start justify-between">
                <div className="flex items-start gap-3">
                  <div
                    className={cn(
                      'flex h-10 w-10 items-center justify-center rounded-lg',
                      existingDoc?.status === 'verified' && 'bg-success-100',
                      existingDoc?.status === 'rejected' && 'bg-danger-100',
                      existingDoc?.status === 'pending' && 'bg-warning-100',
                      !existingDoc && 'bg-gray-100'
                    )}
                  >
                    <FileText
                      className={cn(
                        'h-5 w-5',
                        existingDoc?.status === 'verified' && 'text-success-600',
                        existingDoc?.status === 'rejected' && 'text-danger-600',
                        existingDoc?.status === 'pending' && 'text-warning-600',
                        !existingDoc && 'text-gray-600'
                      )}
                    />
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <h3 className="font-medium text-gray-900">{docType.label}</h3>
                      {docType.required && (
                        <Badge variant="primary" size="sm">
                          Required
                        </Badge>
                      )}
                    </div>
                    <p className="mt-0.5 text-sm text-gray-500">{docType.description}</p>
                  </div>
                </div>

                {!existingDoc && (
                  <button
                    onClick={() => setSelectedType(isExpanded ? null : docType.id)}
                    className={cn(
                      'rounded-lg p-2 transition-colors',
                      isExpanded
                        ? 'bg-primary-100 text-primary-600'
                        : 'text-gray-400 hover:bg-gray-100 hover:text-gray-600'
                    )}
                  >
                    {isExpanded ? (
                      <X className="h-4 w-4" />
                    ) : (
                      <ChevronRight className="h-4 w-4" />
                    )}
                  </button>
                )}

                {existingDoc && (
                  <Badge variant={statusConfig[existingDoc.status].variant} size="sm">
                    {statusConfig[existingDoc.status].label}
                  </Badge>
                )}
              </div>

              {/* Existing Document */}
              {existingDoc && (
                <div className="mt-4">
                  <DocumentCard
                    document={existingDoc}
                    onDelete={() => onDelete(existingDoc.id)}
                    onView={() => onView(existingDoc)}
                  />
                </div>
              )}

              {/* Upload Zone */}
              {isExpanded && !existingDoc && (
                <div className="mt-4">
                  <UploadZone
                    documentType={docType}
                    onUpload={(file) => handleUpload(docType.id, file)}
                    isUploading={isUploading}
                    uploadProgress={uploadProgress}
                  />
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* Help Section */}
      <div className="rounded-xl bg-blue-50 p-5">
        <div className="flex items-start gap-3">
          <AlertCircle className="h-5 w-5 flex-shrink-0 text-blue-600" />
          <div>
            <h4 className="font-medium text-blue-900">Document Requirements</h4>
            <ul className="mt-2 space-y-1 text-sm text-blue-700">
              <li>• Documents must be clear and legible</li>
              <li>• All four corners of the document must be visible</li>
              <li>• Maximum file size: 10MB</li>
              <li>• Accepted formats: PDF, JPG, PNG</li>
              <li>• Documents should not be expired</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}

export default KYCUpload;
