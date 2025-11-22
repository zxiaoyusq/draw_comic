import { Camera, Image, Sparkles } from 'lucide-react'
import { useNavigate } from 'react-router-dom'

export default function HomePage() {
  const navigate = useNavigate()

  const handleQuickUpload = () => {
    navigate('/upload')
  }

  return (
    <div className="min-h-screen p-4">
      {/* Header */}
      <header className="flex justify-between items-center mb-8">
        <div className="flex items-center space-x-2">
          <div className="w-10 h-10 bg-gradient-to-r from-orange-400 to-pink-400 rounded-full flex items-center justify-center">
            <Sparkles className="w-6 h-6 text-white" />
          </div>
          <h1 className="text-2xl font-bold text-gray-800">绘画动画</h1>
        </div>
        <button 
          onClick={() => navigate('/profile')}
          className="w-10 h-10 bg-gradient-to-r from-blue-400 to-purple-400 rounded-full flex items-center justify-center"
        >
          <Image className="w-5 h-5 text-white" />
        </button>
      </header>

      {/* Main Content */}
      <main className="max-w-4xl mx-auto">
        {/* Hero Section */}
        <div className="text-center mb-12">
          <h2 className="text-4xl font-bold text-gray-800 mb-4">
            让孩子的绘画
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-orange-500 to-pink-500">动起来</span>
          </h2>
          <p className="text-lg text-gray-600 mb-8">
            上传孩子的绘画作品，AI自动识别角色和场景，生成精彩的动画故事
          </p>
          
          {/* Quick Upload Button */}
          <button
            onClick={handleQuickUpload}
            className="group relative bg-gradient-to-r from-orange-500 to-pink-500 text-white px-8 py-4 rounded-full text-lg font-semibold shadow-lg hover:shadow-xl transform hover:scale-105 transition-all duration-200"
          >
            <Camera className="inline-block w-6 h-6 mr-2" />
            开始创作
          </button>
        </div>

        {/* Features */}
        <div className="grid md:grid-cols-3 gap-6 mb-12">
          <div className="bg-white rounded-xl p-6 shadow-lg">
            <div className="w-12 h-12 bg-orange-100 rounded-lg flex items-center justify-center mb-4">
              <Camera className="w-6 h-6 text-orange-500" />
            </div>
            <h3 className="text-xl font-semibold text-gray-800 mb-2">智能拍照</h3>
            <p className="text-gray-600">一键拍照上传，自动优化图片质量</p>
          </div>
          
          <div className="bg-white rounded-xl p-6 shadow-lg">
            <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center mb-4">
              <Sparkles className="w-6 h-6 text-blue-500" />
            </div>
            <h3 className="text-xl font-semibold text-gray-800 mb-2">AI识别</h3>
            <p className="text-gray-600">智能识别角色场景，生成精彩故事</p>
          </div>
          
          <div className="bg-white rounded-xl p-6 shadow-lg">
            <div className="w-12 h-12 bg-purple-100 rounded-lg flex items-center justify-center mb-4">
              <Image className="w-6 h-6 text-purple-500" />
            </div>
            <h3 className="text-xl font-semibold text-gray-800 mb-2">动画生成</h3>
            <p className="text-gray-600">自动生成动画，支持配音和分享</p>
          </div>
        </div>

        {/* Gallery Preview */}
        <div className="bg-white rounded-xl p-6 shadow-lg">
          <div className="flex justify-between items-center mb-6">
            <h3 className="text-2xl font-semibold text-gray-800">作品展示</h3>
            <button 
              onClick={() => navigate('/gallery')}
              className="text-blue-500 hover:text-blue-600 font-medium"
            >
              查看全部
            </button>
          </div>
          
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {[1, 2, 3, 4].map((item) => (
              <div key={item} className="aspect-square bg-gradient-to-br from-orange-100 to-pink-100 rounded-lg flex items-center justify-center">
                <div className="text-center">
                  <Image className="w-8 h-8 text-orange-400 mx-auto mb-2" />
                  <p className="text-sm text-gray-600">示例作品 {item}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </main>
    </div>
  )
}