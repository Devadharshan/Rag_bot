import { memo } from 'react'
import Tree from 'react-d3-tree'

const containerStyles = {
  width: '100%',
  height: '440px',
  background: 'rgba(255, 255, 255, 0.02)',
  borderRadius: '16px',
  padding: '12px',
}

const nodeSvgShape = {
  shape: 'circle',
  shapeProps: {
    r: 14,
    fill: '#5c6fff',
    stroke: '#fff',
    strokeWidth: 2,
  },
}

function DocumentTree({ data, onNodeClick }) {
  return (
    <div style={containerStyles}>
      <Tree
        data={data ? [data] : []}
        orientation="vertical"
        pathFunc="elbow"
        translate={{ x: 260, y: 40 }}
        zoomable={true}
        collapsible={true}
        nodeSvgShape={nodeSvgShape}
        styles={{ links: { stroke: '#4b5cfe', strokeWidth: 2 } }}
        onNodeClick={({ nodeData }) => onNodeClick(nodeData)}
      />
    </div>
  )
}

export default memo(DocumentTree)
