import { useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, File, X } from 'lucide-react'
import { cn } from '../../lib/utils'

interface UploadDropzoneProps {
  onFileAccepted: (file: File) => void
  accept?: Record<string, string[]>
  maxSize?: number
  label?: string
  hint?: string
  file?: File | null
  onRemove?: () => void
}

export default function UploadDropzone({
  onFileAccepted,
  accept = { 'text/csv': ['.csv'], 'application/json': ['.json'] },
  maxSize = 50 * 1024 * 1024,
  label = 'Upload file',
  hint = 'CSV or JSON, up to 50 MB',
  file,
  onRemove,
}: UploadDropzoneProps) {
  const onDrop = useCallback((accepted: File[]) => {
    if (accepted[0]) onFileAccepted(accepted[0])
  }, [onFileAccepted])

  const { getRootProps, getInputProps, isDragActive, fileRejections } = useDropzone({
    onDrop, accept, maxSize, multiple: false,
  })

  if (file) {
    return (
      <div className="border border-primary-300 bg-primary-50 rounded-xl p-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-primary-100 rounded-lg flex items-center justify-center">
            <File size={18} className="text-primary-600" />
          </div>
          <div>
            <p className="text-sm font-medium text-slate-800">{file.name}</p>
            <p className="text-xs text-slate-500">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
          </div>
        </div>
        {onRemove && (
          <button onClick={onRemove} className="p-1 rounded-lg hover:bg-primary-100 text-slate-400 hover:text-slate-600">
            <X size={16} />
          </button>
        )}
      </div>
    )
  }

  return (
    <div>
      <div
        {...getRootProps()}
        className={cn(
          'border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-colors',
          isDragActive
            ? 'border-primary-500 bg-primary-50'
            : 'border-slate-300 hover:border-primary-400 hover:bg-slate-50',
        )}
      >
        <input {...getInputProps()} id="file-upload" />
        <Upload size={32} className={cn('mx-auto mb-3', isDragActive ? 'text-primary-500' : 'text-slate-400')} />
        <p className="text-sm font-medium text-slate-700">{isDragActive ? 'Drop it here!' : label}</p>
        <p className="text-xs text-slate-400 mt-1">{hint}</p>
      </div>
      {fileRejections.length > 0 && (
        <p className="text-xs text-red-600 mt-2">
          {fileRejections[0].errors[0].message}
        </p>
      )}
    </div>
  )
}
