import { useEffect } from 'react'
import { ArrowLeft, Loader2, User, TreePine, Home } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { useAppStore } from '../store/appStore'
import { toast } from 'sonner'

export default function RecognitionPage() {
  const navigate = useNavigate()
  const { currentImage, recognizedElements, setRecognizedElements, setIsProcessing, isProcessing } = useAppStore()

  useEffect(() => {
    if (!currentImage) {
      toast.error('请先上传图片')
      navigate('/upload')
      return
    }

    // 开始AI识别过程
    startAIAnalysis()
  }, [currentImage, navigate])

  const startAIAnalysis = async () => {
    try {
      setIsProcessing(true)
      
      // 第一步：上传图片获取drawing_id
        const uploadFormData = new FormData()
        if (currentImage) {
          uploadFormData.append('file', await urlToFile(currentImage))
        } else {
          throw new Error('没有可用的图片')
        }
        uploadFormData.append('title', '儿童绘画作品')
        uploadFormData.append('description', 'AI识别测试')
        uploadFormData.append('user_id', '1')
        
        const uploadResponse = await fetch('http://localhost:8001/api/v1/drawings/upload', {
            method: 'POST',
            body: uploadFormData,
        })

      if (!uploadResponse.ok) {
        throw new Error('图片上传失败')
      }

      const uploadResult = await uploadResponse.json()
      const uploadedDrawingId = uploadResult.data.id

      // 第二步：启动AI分析
        const analyzeResponse = await fetch(`http://localhost:8001/api/v1/drawings/${uploadedDrawingId}/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
        })

      if (!analyzeResponse.ok) {
        throw new Error('AI分析启动失败')
      }

      // 第三步：轮询获取分析结果
      await pollAnalysisResult(uploadedDrawingId)
      
    } catch (error) {
      console.error('AI分析失败:', error)
      toast.error('AI分析失败，请重试')
      setIsProcessing(false)
    }
  }

  const pollAnalysisResult = async (drawingId: number) => {
    const maxAttempts = 30 // 最多尝试30次，每次2秒，总共1分钟
    let attempts = 0

    const poll = async () => {
      try {
        const response = await fetch(`http://localhost:8001/api/v1/drawings/${drawingId}/analysis`)
        
        if (response.ok) {
          const result = await response.json()
          if (result.data && result.data.characters && result.data.scenes) {
            // 转换数据格式以匹配前端期望的格式
            const formattedElements = {
              characters: result.data.characters.map((char: any, index: number) => ({
                id: char.id || String(index + 1),
                name: char.name || char.type || '未知角色',
                position: char.position || { x: 100 + index * 100, y: 150 }
              })),
              scenes: result.data.scenes.map((scene: any, index: number) => ({
                id: scene.id || String(index + 1),
                type: scene.type || scene.name || '未知场景',
                description: scene.description || scene.details || '场景描述'
              }))
            }
            
            setRecognizedElements(formattedElements)
            setIsProcessing(false)
            toast.success('AI识别完成！')
            return
          }
        }
        
        attempts++
        if (attempts < maxAttempts) {
          setTimeout(poll, 2000) // 2秒后重试
        } else {
          throw new Error('获取分析结果超时')
        }
      } catch (error) {
        console.error('轮询分析结果失败:', error)
        attempts++
        if (attempts < maxAttempts) {
          setTimeout(poll, 2000)
        } else {
          toast.error('获取分析结果超时')
          setIsProcessing(false)
        }
      }
    }

    poll()
  }

  // 辅助函数：将图片URL转换为File对象
  const urlToFile = async (url: string): Promise<File> => {
    const response = await fetch(url)
    const blob = await response.blob()
    const filename = 'drawing_' + Date.now() + '.jpg'
    return new File([blob], filename, { type: 'image/jpeg' })
  }

  const handleContinue = () => {
    navigate('/editor')
  }

  const handleRetake = () => {
    navigate('/upload')
  }

  return (
    <div className="min-h-screen p-4">
      {/* Header */}
      <header className="flex items-center mb-6">
        <button 
          onClick={() => navigate('/upload')}
          className="p-2 hover:bg-gray-100 rounded-full"
        >
          <ArrowLeft className="w-6 h-6" />
        </button>
        <h1 className="text-xl font-semibold ml-4">AI智能识别</h1>
      </header>

      <div className="max-w-2xl mx-auto">
        {/* Original Image */}
        <div className="bg-white rounded-xl p-6 shadow-lg mb-6">
          <h2 className="text-lg font-semibold mb-4">原始图片</h2>
          {currentImage && (
            <img
              src={currentImage}
              alt="Original"
              className="w-full max-h-64 object-contain rounded-lg"
            />
          )}
        </div>

        {/* Recognition Status */}
        {isProcessing && (
          <div className="bg-white rounded-xl p-6 shadow-lg mb-6">
            <div className="text-center">
              <Loader2 className="w-12 h-12 text-orange-500 mx-auto mb-4 animate-spin" />
              <h2 className="text-lg font-semibold mb-2">AI正在识别中...</h2>
              <p className="text-gray-600">请稍等，我们正在分析图片中的角色和场景</p>
              <div className="mt-4">
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div className="bg-orange-500 h-2 rounded-full animate-pulse" style={{width: '75%'}}></div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Recognition Results */}
        {!isProcessing && recognizedElements.characters.length > 0 && (
          <>
            <div className="bg-white rounded-xl p-6 shadow-lg mb-6">
              <h2 className="text-lg font-semibold mb-4 flex items-center">
                <User className="w-5 h-5 mr-2 text-orange-500" />
                识别到的角色
              </h2>
              <div className="grid grid-cols-2 gap-4">
                {recognizedElements.characters.map((character) => (
                  <div key={character.id} className="bg-orange-50 rounded-lg p-4">
                    <div className="w-12 h-12 bg-orange-200 rounded-full flex items-center justify-center mb-2">
                      <User className="w-6 h-6 text-orange-600" />
                    </div>
                    <h3 className="font-medium text-gray-800">{character.name}</h3>
                    <p className="text-sm text-gray-600">
                      位置: ({character.position.x}, {character.position.y})
                    </p>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-white rounded-xl p-6 shadow-lg mb-6">
              <h2 className="text-lg font-semibold mb-4 flex items-center">
                <TreePine className="w-5 h-5 mr-2 text-green-500" />
                识别到的场景
              </h2>
              <div className="space-y-3">
                {recognizedElements.scenes.map((scene) => (
                  <div key={scene.id} className="bg-green-50 rounded-lg p-4 flex items-center">
                    <div className="w-10 h-10 bg-green-200 rounded-lg flex items-center justify-center mr-3">
                      <Home className="w-5 h-5 text-green-600" />
                    </div>
                    <div>
                      <h3 className="font-medium text-gray-800">{scene.type}</h3>
                      <p className="text-sm text-gray-600">{scene.description}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </>
        )}

        {/* Action Buttons */}
        {!isProcessing && recognizedElements.characters.length > 0 && (
          <div className="flex space-x-4">
            <button
              onClick={handleRetake}
              className="flex-1 bg-gray-500 text-white py-3 rounded-lg font-semibold hover:bg-gray-600 transition-colors"
            >
              重新上传
            </button>
            <button
              onClick={handleContinue}
              className="flex-1 bg-gradient-to-r from-orange-500 to-pink-500 text-white py-3 rounded-lg font-semibold shadow-lg hover:shadow-xl transform hover:scale-105 transition-all duration-200"
            >
              继续编辑
            </button>
          </div>
        )}
      </div>
    </div>
  )
}