'use client'

import { Layout, Card, Row, Col, Typography, Button, Space } from 'antd'
import {
  FileTextOutlined,
  CommentOutlined,
  TeamOutlined,
  ThunderboltOutlined,
  EditOutlined
} from '@ant-design/icons'

const { Header, Content } = Layout
const { Title, Paragraph } = Typography

export default function Home() {
  const features = [
    {
      title: '笔记采集+评论采集',
      description: '自动采集小红书笔记内容和评论信息，支持关键词搜索和批量处理',
      icon: <FileTextOutlined style={{ fontSize: '32px', color: '#1890ff' }} />,
      status: '已实现'
    },
    {
      title: '笔记新评论监控',
      description: '实时监控指定笔记的新评论，及时通知用户进行互动',
      icon: <CommentOutlined style={{ fontSize: '32px', color: '#52c41a' }} />,
      status: '开发中'
    },
    {
      title: '群控留痕',
      description: '多账号自动化管理，批量进行点赞、评论、关注等操作',
      icon: <TeamOutlined style={{ fontSize: '32px', color: '#faad14' }} />,
      status: '开发中'
    },
    {
      title: '搬运全网爆款笔记',
      description: '自动识别和采集全网热门内容，快速获取优质素材',
      icon: <ThunderboltOutlined style={{ fontSize: '32px', color: '#f5222d' }} />,
      status: '开发中'
    },
    {
      title: '原创笔记发布',
      description: '批量发布原创内容到小红书，支持定时发布和内容管理',
      icon: <EditOutlined style={{ fontSize: '32px', color: '#722ed1' }} />,
      status: '开发中'
    }
  ]

  return (
    <Layout>
      <Header style={{
        background: '#fff',
        boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
        padding: '0 24px'
      }}>
        <Title level={3} style={{ margin: '16px 0', color: '#1890ff' }}>
          小红书工具开发细节
        </Title>
      </Header>

      <Content style={{ padding: '24px', background: '#f0f2f5' }}>
        <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
          <div style={{ textAlign: 'center', marginBottom: '48px' }}>
            <Title level={1}>小红书自动化工具</Title>
            <Paragraph style={{ fontSize: '18px', color: '#666' }}>
              集成笔记采集、评论监控、群控留痕、内容搬运、笔记发布等功能的一站式解决方案
            </Paragraph>
          </div>

          <Row gutter={[24, 24]}>
            {features.map((feature, index) => (
              <Col xs={24} sm={12} lg={8} key={index}>
                <Card
                  hoverable
                  style={{ height: '100%' }}
                  bodyStyle={{ padding: '24px' }}
                >
                  <div style={{ textAlign: 'center', marginBottom: '16px' }}>
                    {feature.icon}
                  </div>
                  <Title level={4} style={{ textAlign: 'center', marginBottom: '12px' }}>
                    {feature.title}
                  </Title>
                  <Paragraph style={{ textAlign: 'center', color: '#666', minHeight: '48px' }}>
                    {feature.description}
                  </Paragraph>
                  <div style={{ textAlign: 'center' }}>
                    <Button
                      type={feature.status === '已实现' ? 'primary' : 'default'}
                      size="small"
                    >
                      {feature.status}
                    </Button>
                  </div>
                </Card>
              </Col>
            ))}
          </Row>

          <div style={{ textAlign: 'center', marginTop: '48px' }}>
            <Space size="large">
              <Button type="primary" size="large" href="/dashboard">
                开始使用
              </Button>
              <Button size="large">
                查看文档
              </Button>
            </Space>
          </div>
        </div>
      </Content>
    </Layout>
  )
}