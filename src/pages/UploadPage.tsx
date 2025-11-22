import { useState } from 'react'
import { ArrowLeft, Camera, Image as ImageIcon, Upload } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { useAppStore } from '../store/appStore'
import { toast } from 'sonner'

export default function UploadPage() {
  const navigate = useNavigate()
  const { setCurrentImage } = useAppStore()
  const [selectedImage, setSelectedImage] = useState<string | null>(null)
  const [title, setTitle] = useState('')
  const [childAge, setChildAge] = useState('')
  const [description, setDescription] = useState('')

  const handleImageUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (file) {
      const reader = new FileReader()
      reader.onload = (e) => {
        const imageUrl = e.target?.result as string
        setSelectedImage(imageUrl)
        setCurrentImage(imageUrl)
      }
      reader.readAsDataURL(file)
    }
  }

  const handleCameraCapture = () => {
    // 模拟相机功能
    const input = document.createElement('input')
    input.type = 'file'
    input.accept = 'image/*'
    input.capture = 'environment'
    input.onchange = (e) => {
      const file = (e.target as HTMLInputElement).files?.[0]
      if (file) {
        const reader = new FileReader()
        reader.onload = (e) => {
          const imageUrl = e.target?.result as string
          setSelectedImage(imageUrl)
          setCurrentImage(imageUrl)
        }
        reader.readAsDataURL(file)
      }
    }
    input.click()
  }

  const handleSubmit = () => {
    if (!selectedImage) {
      toast.error('请先上传图片')
      return
    }
    if (!title.trim()) {
      toast.error('请输入作品标题')
      return
    }
    if (!childAge.trim()) {
      toast.error('请输入孩子年龄')
      return
    }

    toast.success('上传成功！开始AI识别...')
    navigate('/recognition')
  }

  return (
    <div className="min-h-screen p-4">
      {/* Header */}
      <header className="flex items-center mb-6">
        <button 
          onClick={() => navigate('/')}
          className="p-2 hover:bg-gray-100 rounded-full"
        >
          <ArrowLeft className="w-6 h-6" />
        </button>
        <h1 className="text-xl font-semibold ml-4">上传作品</h1>
      </header>

      <div className="max-w-2xl mx-auto">
        {/* Image Upload Section */}
        <div className="bg-white rounded-xl p-6 shadow-lg mb-6">
          <h2 className="text-lg font-semibold mb-4">选择图片</h2>
          
          {!selectedImage ? (
            <div className="grid grid-cols-2 gap-4">
              <button
                onClick={handleCameraCapture}
                className="aspect-square bg-gradient-to-br from-orange-100 to-pink-100 rounded-lg flex flex-col items-center justify-center hover:from-orange-200 hover:to-pink-200 transition-all"
              >
                <Camera className="w-12 h-12 text-orange-500 mb-2" />
                <span className="text-orange-700 font-medium">拍照上传</span>
              </button>
              
              <label className="aspect-square bg-gradient-to-br from-blue-100 to-purple-100 rounded-lg flex flex-col items-center justify-center hover:from-blue-200 hover:to-purple-200 transition-all cursor-pointer">
                <ImageIcon className="w-12 h-12 text-blue-500 mb-2" />
                <span className="text-blue-700 font-medium">相册选择</span>
                <input
                  type="file"
                  accept="image/*"
                  onChange={handleImageUpload}
                  className="hidden"
                />
              </label>
            </div>
          ) : (
            <div className="relative">
              <img
                src={selectedImage}
                alt="Selected"
                className="w-full max-h-80 object-contain rounded-lg"
              />
              <button
                onClick={() => {
                  setSelectedImage(null)
                  setCurrentImage(null)
                }}
                className="absolute top-2 right-2 bg-red-500 text-white p-2 rounded-full hover:bg-red-600"
              >
                ×
              </button>
            </div>
          )}
        </div>

        {/* Form Section */}
        <div className="bg-white rounded-xl p-6 shadow-lg mb-6">
          <h2 className="text-lg font-semibold mb-4">作品信息</h2>
          
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                作品标题
              </label>
              <input
                type="text"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="给这幅作品起个名字"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                孩子年龄
              </label>
              <input
                type="number"
                value={childAge}
                onChange={(e) => setChildAge(e.target.value)}
                placeholder="请输入孩子年龄"
                min="3"
                max="12"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                创作说明（可选）
              </label>
              <textarea
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="描述一下这幅作品的创作想法"
                rows={3}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
              />
            </div>
          </div>
        </div>

        {/* Submit Button */}
        <button
          onClick={handleSubmit}
          className="w-full bg-gradient-to-r from-orange-500 to-pink-500 text-white py-3 rounded-lg font-semibold shadow-lg hover:shadow-xl transform hover:scale-105 transition-all duration-200 flex items-center justify-center"
        >
          <Upload className="w-5 h-5 mr-2" />
          开始AI识别
        </button>
      </div>
    </div>
  )
}