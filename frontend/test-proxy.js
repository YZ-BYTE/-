// 测试图片代理
async function testProxy() {
  try {
    const response = await fetch('http://localhost:8001/api/proxy/image?url=https://img2.doubanio.com/view/photo/s_ratio_poster/public/p480747492.webp');
    const blob = await response.blob();
    console.log('Response status:', response.status);
    console.log('Content-Type:', response.headers.get('Content-Type'));
    console.log('Blob size:', blob.size);
    if (blob.size < 1000) {
      const text = await blob.text();
      console.log('Content:', text);
    }
  } catch (error) {
    console.error('Error:', error);
  }
}

testProxy();
