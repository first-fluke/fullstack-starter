import { NodeSDK } from "@opentelemetry/sdk-node";
import { createNodeSdkConfig } from "./instrumentation.config";

const sdk = new NodeSDK(createNodeSdkConfig());

sdk.start();
