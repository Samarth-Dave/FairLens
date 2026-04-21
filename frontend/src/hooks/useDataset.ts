import { useMutation } from '@tanstack/react-query'
import api from '../lib/api'

export function useUploadDataset() {
  return useMutation({
    mutationFn: async (formData: FormData) => {
      const { data } = await api.post('/datasets/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      return data
    },
  })
}

export function useScanDataset() {
  return useMutation({
    mutationFn: async ({ datasetId, declaredSensitiveCols }: { datasetId: string; declaredSensitiveCols: string[] }) => {
      const { data } = await api.post(`/datasets/${datasetId}/scan`, { declaredSensitiveCols })
      return data
    },
  })
}

export function useGetDataset(datasetId: string) {
  const { useQuery } = require('@tanstack/react-query')
  return useQuery({
    queryKey: ['datasets', datasetId],
    queryFn: () => api.get(`/datasets/${datasetId}`).then(r => r.data),
    enabled: !!datasetId,
  })
}
